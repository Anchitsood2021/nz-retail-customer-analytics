"""Check accounting, key integrity, source-period parsing and calendar boundaries."""
import pandas as pd
import pytest

from src.analysis import kpis, rfm
from src.cleaning import clean
from src.generation import generate
from src.ingestion import load_benchmarks
from src.utils import rounded_percent


def test_benchmark_months_preserve_october():
    monthly = load_benchmarks()["benchmark_monthly"]
    assert not monthly.duplicated(["sector", "month_start"]).any()
    for sector in ["Durables", "Apparel"]:
        dates = pd.to_datetime(monthly.loc[monthly.sector == sector, "month_start"])
        assert list(dates) == list(pd.date_range("2023-04-01", "2026-09-01", freq="MS"))


def test_all_sixteen_regions():
    regions = load_benchmarks()["benchmark_regions"]
    assert set(regions.region_key) == set(range(1, 17))
    assert regions.region_name.nunique() == 16
    assert (regions.value_nzd > 0).all()


@pytest.mark.parametrize("amount,expected", [(10, 2), (-10, -2), (9, 1), (-9, -1), (0, 0), (12345, 1852)])
def test_gst_half_away_from_zero(amount, expected):
    assert rounded_percent(pd.Series([amount]), 15).iloc[0] == expected


def test_defects_account_for_every_row(example):
    config, dims, raw, fact, rejected, audit = example
    assert len(raw) == len(fact) + len(rejected) + 10
    assert len(rejected) == 8
    assert set(rejected.reason) == {"invalid_date", "invalid_quantity", "unknown_product_key", "negative_unit_amount"}
    assert fact.line_id.is_unique
    assert audit["raw_rows"] == len(raw)


def test_conflicting_duplicates_are_not_silently_dropped(example):
    config, dims, raw, fact, rejected, audit = example
    conflicting = raw.iloc[[0]].copy()
    conflicting["quantity"] = 7
    with pytest.raises(ValueError, match="Conflicting"):
        clean(pd.concat([raw, conflicting], ignore_index=True), dims, config)


def test_corrupt_return_is_rejected(example):
    config, dims, raw, fact, rejected, audit = example
    changed = raw.copy()
    position = changed.index[changed.event_type == "Return"][0]
    changed.loc[position, "unit_price_cents"] += 1
    with pytest.raises(ValueError, match="reverse"):
        clean(changed, dims, config)


def test_orphan_return_is_rejected(example):
    config, dims, raw, fact, rejected, audit = example
    changed = raw.copy()
    position = changed.index[changed.event_type == "Return"][0]
    changed.loc[position, "original_line_id"] = 999999
    with pytest.raises(ValueError, match="orphan"):
        clean(changed, dims, config)


def test_money_reconciles(example):
    fact = example[3]
    assert (fact.net_sales_cents == fact.gross_sales_cents - fact.discount_cents).all()
    assert (fact.profit_cents == fact.net_sales_cents - fact.cost_cents).all()
    assert (fact.sales_incl_gst_cents == fact.net_sales_cents + fact.gst_cents).all()


def test_returns_reverse_original_cents(example):
    fact = example[3]
    paired = fact.loc[fact.event_type == "Return"].merge(fact.loc[fact.event_type == "Sale"], left_on="original_line_id", right_on="line_id", suffixes=("_return", "_sale"), validate="one_to_one")
    assert len(paired) > 0
    for column in ["quantity", "net_sales_cents", "gst_cents", "cost_cents", "profit_cents"]:
        assert (paired[column + "_return"] == -paired[column + "_sale"]).all()
    assert (paired.event_date_return > paired.event_date_sale).all()


def test_multiple_lines_do_not_multiply_orders(example):
    config, dims, raw, fact, rejected, audit = example
    result = kpis(fact)
    assert result["purchase_orders"] == config["orders"]
    assert len(fact) > result["purchase_orders"]


def test_guests_are_excluded_from_customer_rates(example):
    fact = example[3]
    guests = fact.loc[fact.customer_key == 0]
    assert len(guests) > 0
    result = kpis(guests)
    assert result["active_customers"] == 0
    assert result["repeat_purchase_rate"] is None
    assert result["purchase_orders"] > 0


def test_empty_denominators_remain_unavailable(example):
    result = kpis(example[3].iloc[:0])
    assert result["net_sales_cents"] == 0
    assert result["average_order_value_nzd"] is None
    assert result["gross_margin"] is None


@pytest.mark.parametrize("date", ["2023-07-14", "2024-06-28", "2025-06-20", "2026-07-10"])
def test_matariki_in_calendar(example, date):
    calendar = example[1]["dim_date"].set_index("date")
    assert "Matariki" in calendar.loc[pd.Timestamp(date), "national_holiday"]


def test_fiscal_year_boundary(example):
    calendar = example[1]["dim_date"].set_index("date")
    assert calendar.loc["2026-03-31", "fiscal_year"] == 2026
    assert calendar.loc["2026-04-01", "fiscal_year"] == 2027
    assert calendar.loc["2026-04-01", "fiscal_month"] == 1
    assert calendar.loc["2026-03-31", "fiscal_month"] == 12


def test_calendar_has_no_missing_dates(example):
    calendar = example[1]["dim_date"]
    assert calendar.date.is_unique
    assert calendar.date.diff().dropna().eq(pd.Timedelta(days=1)).all()


def test_store_anniversary_is_location_specific(example):
    dims = example[1]
    auckland = dims["dim_store"].query("region_key == 2").iloc[0].store_key
    dates = dims["store_calendar"].loc[dims["store_calendar"].store_key == auckland].set_index("date_key")
    assert "Anniversary" in dates.loc[20260126, "holiday_name"]


def test_seed_reproduces_input(example):
    config = example[0]
    dims, raw = generate(config, load_benchmarks())
    pd.testing.assert_frame_equal(raw, example[2])


def test_rfm_includes_nonbuyers_but_not_guests(example):
    config, dims, raw, fact, rejected, audit = example
    scored = rfm(fact, dims["dim_customer"], config["end_date"])
    assert len(scored) == config["customers"]
    assert scored.customer_key.min() == 1
    assert scored.customer_key.is_unique
    assert (scored.loc[scored.frequency_orders == 0, "segment"] == "Inactive").all()


def test_rfm_frequency_counts_orders(example):
    config, dims, raw, fact, rejected, audit = example
    scored = rfm(fact, dims["dim_customer"], config["end_date"])
    recent = fact.loc[(fact.event_type == "Sale") & (fact.event_date >= "2025-10-01") & (fact.customer_key > 0)]
    assert scored.frequency_orders.sum() == recent[["order_id", "customer_key"]].drop_duplicates().shape[0]


def test_future_transactions_excluded_from_rfm(example):
    config, dims, raw, fact, rejected, audit = example
    original = rfm(fact, dims["dim_customer"], config["end_date"])
    future = fact.iloc[[0]].copy()
    future["event_date"] = pd.Timestamp("2026-10-01")
    extended = rfm(pd.concat([fact, future]), dims["dim_customer"], config["end_date"])
    pd.testing.assert_frame_equal(original, extended)
