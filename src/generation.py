"""Generate a fictional retailer; only benchmark aggregates are real NZ data."""
from __future__ import annotations

from typing import Any

import holidays
import numpy as np
import pandas as pd

from src.utils import rounded_percent

SUBDIVISIONS = ["NTL", "AUK", "WKO", "BOP", "GIS", "HKB", "TKI", "MWT", "WGN", "TAS", "NSN", "MBH", "WTC", "CAN", "OTA", "STL"]
TOWNS = ["Whangarei", "Auckland", "Hamilton", "Tauranga", "Gisborne", "Napier", "New Plymouth", "Palmerston North", "Wellington", "Richmond", "Nelson", "Blenheim", "Greymouth", "Christchurch", "Dunedin", "Invercargill"]
CATEGORIES = ["Homewares", "Electronics", "Apparel", "Outdoor", "Personal care"]


def make_calendar(config: dict[str, Any], stores: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Keep complete fiscal years, national dates and store-specific holidays."""
    dates = pd.date_range(config["start_date"], config["calendar_end"])
    national = holidays.NZ(years=range(dates[0].year, dates[-1].year + 1), observed=True)
    calendar = pd.DataFrame({"date": dates})
    calendar["date_key"] = calendar.date.dt.strftime("%Y%m%d").astype("int64")
    calendar["year"] = calendar.date.dt.year
    calendar["month_number"] = calendar.date.dt.month
    calendar["month_start"] = calendar.date.dt.to_period("M").dt.to_timestamp()
    calendar["year_month"] = calendar.date.dt.strftime("%Y-%m")
    calendar["fiscal_year"] = calendar.year + (calendar.month_number >= 4).astype(int)
    calendar["fiscal_month"] = ((calendar.month_number - 4) % 12) + 1
    calendar["weekday_number"] = calendar.date.dt.dayofweek + 1
    calendar["is_weekend"] = (calendar.weekday_number >= 6).astype(int)
    calendar["national_holiday"] = [national.get(d.date(), "") for d in dates]
    calendar["is_national_holiday"] = (calendar.national_holiday != "").astype(int)
    calendar["is_observed_data"] = (calendar.date <= config["end_date"]).astype(int)
    store_calendars = []
    for store in stores.itertuples():
        regional = holidays.NZ(years=range(dates[0].year, dates[-1].year + 1), subdiv=store.holiday_subdivision, observed=True)
        names = [regional.get(d.date(), "") for d in dates]
        store_calendars.append(pd.DataFrame({"date_key": calendar.date_key, "store_key": store.store_key,
                                            "holiday_name": names, "is_public_holiday": [int(bool(name)) for name in names]}))
    return calendar, pd.concat(store_calendars, ignore_index=True)


def generate(config: dict[str, Any], benchmarks: dict[str, pd.DataFrame]) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    """Create heterogeneous purchasing, seasonality, discounts and full-line returns.

    Each known customer belongs to one sales region. Online orders are fulfilled
    within that region. Guests have key zero and are excluded from customer KPIs.
    """
    rng = np.random.default_rng(config["seed"])
    regions = benchmarks["benchmark_regions"][["region_key", "region_name", "value_nzd"]].copy()
    regions["benchmark_share"] = regions.value_nzd / regions.value_nzd.sum()
    regions = regions.drop(columns="value_nzd")
    regions["holiday_subdivision"] = SUBDIVISIONS
    region_keys = regions.region_key.to_numpy()
    region_prob = regions.benchmark_share.to_numpy()
    # Every region has a store; additional branches follow broad market size.
    store_regions = np.concatenate([region_keys, rng.choice(region_keys, config["stores"] - 16, p=region_prob)])
    stores = pd.DataFrame({"store_key": np.arange(1, config["stores"] + 1), "region_key": store_regions})
    stores["store_name"] = [f"Harbour Retail {TOWNS[r-1]} {s:02d}" for s, r in zip(stores.store_key, stores.region_key)]
    stores["town"] = [TOWNS[r-1] for r in stores.region_key]
    stores["holiday_subdivision"] = [SUBDIVISIONS[r-1] for r in stores.region_key]
    customers = pd.DataFrame({"customer_key": np.arange(1, config["customers"] + 1),
                              "region_key": rng.choice(region_keys, config["customers"], p=region_prob)})
    customers["customer_label"] = [f"Synthetic customer {k:05d}" for k in customers.customer_key]
    customers["is_registered"] = 1
    customers = pd.concat([pd.DataFrame([{"customer_key": 0, "region_key": 0, "customer_label": "Unidentified guest", "is_registered": 0}]), customers], ignore_index=True)
    product_keys = np.arange(1, config["products"] + 1)
    category_index = (product_keys - 1) % len(CATEGORIES)
    base_prices = np.array([6500, 28000, 8500, 12000, 3500])
    prices = (base_prices[category_index] * rng.lognormal(0, 0.4, config["products"])).round().astype(int)
    cost_ratios = np.array([0.49, 0.74, 0.43, 0.57, 0.46])
    products = pd.DataFrame({"product_key": product_keys, "category": np.array(CATEGORIES)[category_index],
                             "list_price_cents": prices, "standard_cost_cents": (prices * cost_ratios[category_index]).round().astype(int)})
    products["product_name"] = [f"{category} item {key:03d}" for key, category in zip(product_keys, products.category)]
    channels = pd.DataFrame({"channel_key": [1, 2], "channel_name": ["Store", "Online"]})
    dates, store_calendar = make_calendar(config, stores)
    available = dates.loc[dates.date <= config["end_date"]].copy()
    bench = benchmarks["benchmark_monthly"].copy()
    bench["month_start"] = pd.to_datetime(bench.month_start)
    pivot = bench.pivot(index="month_start", columns="sector", values="value_nzd")
    # Separate normalisation prevents the larger sector from swallowing Apparel.
    monthly_weights = 0.8 * pivot.Durables / pivot.Durables.mean() + 0.2 * pivot.Apparel / pivot.Apparel.mean()
    day_weight = available.month_start.map(monthly_weights).to_numpy() / available.date.dt.days_in_month.to_numpy()
    day_weight *= np.array([0.85, 0.85, 0.9, 1.0, 1.1, 1.3, 1.15])[available.weekday_number.to_numpy() - 1]
    # Renormalise inside each month so weekday mix does not alter benchmark weights.
    weight_frame = pd.DataFrame({"month": available.month_start, "weight": day_weight})
    day_weight = day_weight / weight_frame.groupby("month").weight.transform("sum").to_numpy()
    day_weight *= available.month_start.map(monthly_weights).to_numpy()
    order_dates = rng.choice(available.date.to_numpy(), config["orders"], p=day_weight / day_weight.sum())
    activity = rng.lognormal(0, 1.05, config["customers"])
    order_customers = rng.choice(np.arange(1, config["customers"] + 1), config["orders"], p=activity / activity.sum())
    guests = rng.random(config["orders"]) < config["guest_probability"]
    order_customers[guests] = 0
    order_regions = customers.set_index("customer_key").region_key.reindex(order_customers).to_numpy()
    order_regions[guests] = rng.choice(region_keys, guests.sum(), p=region_prob)
    order_stores = np.empty(config["orders"], dtype=int)
    for region in region_keys:
        positions = np.flatnonzero(order_regions == region)
        order_stores[positions] = rng.choice(stores.loc[stores.region_key == region, "store_key"], len(positions))
    online_probability = 0.23 + 0.035 * (pd.DatetimeIndex(order_dates).year - 2023)
    order_channels = np.where(rng.random(config["orders"]) < online_probability, 2, 1)
    line_counts = rng.choice([1, 2, 3, 4], config["orders"], p=[0.42, 0.35, 0.18, 0.05])
    order_index = np.repeat(np.arange(config["orders"]), line_counts)
    count = len(order_index)
    product_index = rng.choice(config["products"], count)
    price_factor = 1 + 0.025 * (pd.DatetimeIndex(order_dates[order_index]).year - 2023)
    price = (prices[product_index] * price_factor).round().astype(int)
    unit_cost = (products.standard_cost_cents.to_numpy()[product_index] * price_factor).round().astype(int)
    discount_pct = rng.choice([0, 5, 10, 15, 20], count, p=[0.55, 0.15, 0.15, 0.1, 0.05])
    online_promotions = (order_channels[order_index] == 2) & (rng.random(count) < 0.25)
    discount_pct[online_promotions] = np.minimum(discount_pct[online_promotions] + 10, 30)
    raw = pd.DataFrame({"line_id": np.arange(1, count + 1), "original_line_id": np.arange(1, count + 1),
                         "order_id": order_index + 1, "event_date": pd.to_datetime(order_dates[order_index]).strftime("%Y-%m-%d"),
                         "event_type": "Sale", "region_key": order_regions[order_index], "store_key": order_stores[order_index],
                         "customer_key": order_customers[order_index], "product_key": product_index + 1,
                         "channel_key": order_channels[order_index], "quantity": rng.choice([1, 2, 3], count, p=[0.82, 0.15, 0.03]),
                         "unit_price_cents": price, "unit_cost_cents": unit_cost, "discount_pct": discount_pct})
    returns = raw.loc[rng.random(count) < config["return_probability"]].copy()
    return_dates = pd.to_datetime(returns.event_date) + pd.to_timedelta(rng.integers(1, 31, len(returns)), unit="D")
    returns["event_date"] = return_dates.dt.strftime("%Y-%m-%d")
    returns = returns.loc[returns.event_date <= config["end_date"]].copy()
    returns["line_id"] = np.arange(count + 1, count + len(returns) + 1)
    returns["event_type"] = "Return"
    returns["quantity"] *= -1
    raw = pd.concat([raw, returns], ignore_index=True)
    # Controlled source defects are added after the valid business ledger.
    duplicates = raw.iloc[:config["duplicates_to_inject"]].copy()
    invalid = raw.iloc[:config["invalid_rows_to_inject"]].copy()
    invalid["line_id"] = np.arange(len(raw) + 1, len(raw) + len(invalid) + 1)
    invalid["original_line_id"] = invalid.line_id
    quarter = len(invalid) // 4
    invalid.loc[invalid.index[:quarter], "event_date"] = "not-a-date"
    invalid.loc[invalid.index[quarter:2*quarter], "quantity"] = 0
    invalid.loc[invalid.index[2*quarter:3*quarter], "product_key"] = 999999
    invalid.loc[invalid.index[3*quarter:], "unit_price_cents"] = -1
    raw = pd.concat([raw, duplicates, invalid], ignore_index=True)
    raw.loc[raw.index[300:800], "event_type"] = raw.loc[raw.index[300:800], "event_type"].str.lower().radd(" ").add(" ")
    dims = {"dim_region": regions, "dim_store": stores, "dim_customer": customers,
            "dim_product": products, "dim_channel": channels, "dim_date": dates, "store_calendar": store_calendar}
    return dims, raw


def monetary_columns(frame: pd.DataFrame, gst_percent: int = 15) -> pd.DataFrame:
    """Calculate the ledger using integer cents, including symmetric returns."""
    result = frame.copy()
    result["gross_sales_cents"] = result.quantity * result.unit_price_cents
    result["discount_cents"] = rounded_percent(result.gross_sales_cents, result.discount_pct)
    result["net_sales_cents"] = result.gross_sales_cents - result.discount_cents
    result["gst_cents"] = rounded_percent(result.net_sales_cents, gst_percent)
    result["sales_incl_gst_cents"] = result.net_sales_cents + result.gst_cents
    result["cost_cents"] = result.quantity * result.unit_cost_cents
    result["profit_cents"] = result.net_sales_cents - result.cost_cents
    return result
