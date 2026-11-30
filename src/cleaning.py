"""Normalise source records, reject ambiguous duplicates and quarantine defects."""
from __future__ import annotations

from typing import Any

import pandas as pd

from src.generation import monetary_columns

INTEGER_COLUMNS = ["line_id", "original_line_id", "order_id", "region_key", "store_key", "customer_key", "product_key", "channel_key", "quantity", "unit_price_cents", "unit_cost_cents", "discount_pct"]


def clean(raw: pd.DataFrame, dimensions: dict[str, pd.DataFrame], config: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Return a clean fact, quarantined rows with reasons, and a count audit."""
    frame = raw.copy()
    frame["event_type"] = frame.event_type.astype(str).str.strip().str.title()
    whitespace = int((frame.event_type != raw.event_type).sum())
    duplicates = frame.duplicated().sum()
    frame = frame.drop_duplicates().copy()
    if frame.line_id.duplicated().any():
        raise ValueError("Conflicting records share a line_id; do not arbitrarily keep the first.")
    for column in INTEGER_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    dates = pd.to_datetime(frame.event_date, format="%Y-%m-%d", errors="coerce")
    reasons = pd.Series("", index=frame.index)

    def reject(mask: pd.Series, reason: str) -> None:
        """Retain all applicable reasons instead of hiding secondary failures."""
        reasons.loc[mask.fillna(True)] += reason + ";"

    reject(dates.isna() | ~dates.between(config["start_date"], config["end_date"]), "invalid_date")
    reject(frame[INTEGER_COLUMNS].isna().any(axis=1) | ((frame[INTEGER_COLUMNS] % 1) != 0).any(axis=1), "invalid_integer")
    reject(~frame.event_type.isin(["Sale", "Return"]), "invalid_event_type")
    reject((frame.quantity == 0) | ((frame.event_type == "Sale") & (frame.quantity < 0)) | ((frame.event_type == "Return") & (frame.quantity > 0)), "invalid_quantity")
    reject((frame.unit_price_cents < 0) | (frame.unit_cost_cents < 0), "negative_unit_amount")
    reject(~frame.discount_pct.between(0, 100), "invalid_discount")
    reject((frame.line_id <= 0) | (frame.order_id <= 0) | (frame.original_line_id <= 0), "invalid_identifier")
    for table, key in [("dim_region", "region_key"), ("dim_store", "store_key"), ("dim_customer", "customer_key"), ("dim_product", "product_key"), ("dim_channel", "channel_key")]:
        reject(~frame[key].isin(dimensions[table][key]), "unknown_" + key)
    store_regions = dimensions["dim_store"].set_index("store_key").region_key
    reject(frame.store_key.map(store_regions) != frame.region_key, "store_region_mismatch")
    customer_regions = dimensions["dim_customer"].set_index("customer_key").region_key
    reject((frame.customer_key != 0) & (frame.customer_key.map(customer_regions) != frame.region_key), "customer_region_mismatch")
    quarantine = frame.loc[reasons != ""].copy()
    quarantine["reason"] = reasons.loc[reasons != ""].str.rstrip(";")
    valid = frame.loc[reasons == ""].copy()
    valid[INTEGER_COLUMNS] = valid[INTEGER_COLUMNS].astype("int64")
    valid["event_date"] = dates.loc[valid.index]
    valid["date_key"] = valid.event_date.dt.strftime("%Y%m%d").astype("int64")
    sales = valid.loc[valid.event_type == "Sale"].set_index("line_id")
    returns = valid.loc[valid.event_type == "Return"]
    if (sales.index != sales.original_line_id).any():
        raise ValueError("Sale line must refer to itself")
    if returns.original_line_id.duplicated().any() or not returns.original_line_id.isin(sales.index).all():
        raise ValueError("Duplicate or orphan return")
    if len(returns):
        original = sales.reindex(returns.original_line_id).set_axis(returns.index)
        same = ["order_id", "region_key", "store_key", "customer_key", "product_key", "channel_key", "unit_price_cents", "unit_cost_cents", "discount_pct"]
        if not (returns[same] == original[same]).all().all() or not (returns.quantity == -original.quantity).all():
            raise ValueError("Return does not reverse the original sale line")
        if not (returns.event_date > original.event_date).all():
            raise ValueError("Return must occur after its original sale")
    result = monetary_columns(valid, config["gst_percent"]).sort_values("line_id").reset_index(drop=True)
    audit = {"raw_rows": len(raw), "exact_duplicates_removed": int(duplicates), "normalised_event_labels": whitespace,
             "quarantined_rows": len(quarantine), "clean_rows": len(result), "sale_lines": int((result.event_type == "Sale").sum()),
             "return_lines": int((result.event_type == "Return").sum()), "quarantine_reasons": quarantine.reason.value_counts().to_dict()}
    if audit["raw_rows"] != audit["exact_duplicates_removed"] + audit["quarantined_rows"] + audit["clean_rows"]:
        raise AssertionError("Row accounting failed")
    return result, quarantine, audit
