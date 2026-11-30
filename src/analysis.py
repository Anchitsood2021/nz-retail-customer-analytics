"""Independent pandas calculations, RFM rules and observational statistics."""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def kpis(fact: pd.DataFrame) -> dict[str, int | float | None]:
    """Use event-period accounting; returns reduce revenue when they occur."""
    sales = fact.loc[fact.event_type == "Sale"]
    purchases = sales[["order_id", "customer_key"]].drop_duplicates()
    known = purchases.loc[purchases.customer_key > 0].groupby("customer_key").size()
    net = int(fact.net_sales_cents.sum())
    cost = int(fact.cost_cents.sum())
    orders = len(purchases)
    sold_units = int(sales.quantity.sum())
    returned_units = int(-fact.loc[fact.event_type == "Return", "quantity"].sum())
    return {"net_sales_cents": net, "cost_cents": cost, "profit_cents": net - cost,
            "gst_cents": int(fact.gst_cents.sum()), "sales_incl_gst_cents": int(fact.sales_incl_gst_cents.sum()),
            "purchase_orders": orders, "active_customers": len(known), "repeat_customers": int((known >= 2).sum()),
            "repeat_purchase_rate": float((known >= 2).mean()) if len(known) else None,
            "gross_margin": (net - cost) / net if net else None,
            "average_order_value_nzd": net / 100 / orders if orders else None,
            "sold_units": sold_units, "returned_units": returned_units,
            "return_unit_rate": returned_units / sold_units if sold_units else None}


def rfm(fact: pd.DataFrame, customers: pd.DataFrame, as_of: str, window_days: int = 365) -> pd.DataFrame:
    """Score all registered customers with explicit, tie-safe business bands.

    Recency uses the most recent purchase in all history. Frequency and monetary
    value use the last 365 inclusive dates. Net monetary value is not clipped.
    """
    end = pd.Timestamp(as_of)
    start = end - pd.Timedelta(days=window_days - 1)
    history = fact.loc[(fact.customer_key > 0) & (fact.event_date <= end)]
    purchase = history.loc[history.event_type == "Sale"]
    recent = history.loc[history.event_date >= start]
    recent_orders = recent.loc[recent.event_type == "Sale", ["customer_key", "order_id"]].drop_duplicates()
    result = customers.loc[customers.customer_key > 0, ["customer_key", "region_key"]].copy().set_index("customer_key")
    result["as_of_date"] = end
    result["recency_days"] = (end - purchase.groupby("customer_key").event_date.max()).dt.days.astype("Int64")
    result["frequency_orders"] = recent_orders.groupby("customer_key").size().reindex(result.index, fill_value=0)
    result["monetary_cents"] = recent.groupby("customer_key").net_sales_cents.sum().reindex(result.index, fill_value=0)
    r = result.recency_days.fillna(999999).to_numpy(dtype=int)
    f = result.frequency_orders.to_numpy()
    m = result.monetary_cents.to_numpy()
    result["r_score"] = np.select([r <= 30, r <= 60, r <= 90, r <= 180], [5, 4, 3, 2], default=1)
    result["f_score"] = np.select([f >= 12, f >= 6, f >= 3, f >= 2], [5, 4, 3, 2], default=1)
    result["m_score"] = np.select([m >= 200000, m >= 100000, m >= 50000, m >= 20000], [5, 4, 3, 2], default=1)
    result["segment"] = np.select([
        f == 0,
        (result.r_score >= 4) & (result.f_score >= 4) & (result.m_score >= 4),
        (f >= 6) & (r <= 90),
        (f >= 3) & (r > 90),
        (r <= 30) & (f <= 2),
    ], ["Inactive", "Champions", "Loyal", "At risk", "Recent"], default="Developing")
    return result.reset_index()


def scope_definitions(config: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Explicit comparable periods prevent full-year versus YTD comparisons."""
    return {
        "All data": {"start": config["start_date"], "end": config["end_date"], "region": None},
        "Auckland": {"start": config["start_date"], "end": config["end_date"], "region": 2},
        "FY2026": {"start": "2025-04-01", "end": "2026-03-31", "region": None},
        "FY2027 YTD": {"start": "2026-04-01", "end": config["end_date"], "region": None},
        "FY2026 comparable YTD": {"start": "2025-04-01", "end": "2025-09-30", "region": None},
    }


def calculate_scopes(fact: pd.DataFrame, config: dict[str, Any]) -> dict[str, dict[str, int | float | None]]:
    """Compute metrics on each acceptance-test slice with pandas only."""
    results = {}
    for name, scope in scope_definitions(config).items():
        mask = fact.event_date.between(scope["start"], scope["end"])
        if scope["region"] is not None:
            mask &= fact.region_key == scope["region"]
        results[name] = kpis(fact.loc[mask])
    return results


def bootstrap_order_values(fact: pd.DataFrame, seed: int) -> dict[str, Any]:
    """Customer-cluster bootstrap for the online-minus-store sale-order mean.

    Known customers are sampling clusters. Guest orders each form their own
    cluster. This estimates sampling variability in a synthetic observational
    comparison; it does not estimate the causal effect of changing channel.
    Returns are excluded here so the statistic is purchase basket value.
    """
    orders = fact.loc[fact.event_type == "Sale"].groupby(["order_id", "customer_key", "channel_key"], as_index=False).net_sales_cents.sum()
    orders["cluster"] = np.where(orders.customer_key > 0, orders.customer_key, -orders.order_id)
    summary = orders.groupby(["cluster", "channel_key"]).net_sales_cents.agg(["sum", "count"]).unstack(fill_value=0)
    values = summary.reindex(columns=pd.MultiIndex.from_product([["sum", "count"], [1, 2]]), fill_value=0).to_numpy()
    rng = np.random.default_rng(seed)
    differences = []
    for _ in range(500):
        sampled = values[rng.integers(0, len(values), len(values))].sum(axis=0)
        differences.append((sampled[1] / sampled[3] - sampled[0] / sampled[2]) / 100)
    means = orders.groupby("channel_key").net_sales_cents.mean() / 100
    return {"statistic": "Online minus Store mean sale-order value, NZD, excluding returns",
            "estimate_nzd": float(means.loc[2] - means.loc[1]),
            "ci_95_low_nzd": float(np.percentile(differences, 2.5)), "ci_95_high_nzd": float(np.percentile(differences, 97.5)),
            "bootstrap_replicates": 500, "seed": seed, "clusters": len(values),
            "limitation": "Synthetic observational data; customer-level resampling does not establish a causal channel effect."}
