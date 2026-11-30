"""Write numeric evidence, benchmark comparisons and reproducible static figures."""
from __future__ import annotations

from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd

from src.utils import ROOT, write_csv, write_json

COLOURS = ["#183153", "#007F86", "#C06A20", "#6D5A8E", "#678064", "#A44248"]


def create_reports(fact: pd.DataFrame, dimensions: dict[str, pd.DataFrame], rfm: pd.DataFrame,
                   benchmarks: dict[str, pd.DataFrame], scopes: dict[str, Any], statistics: dict[str, Any]) -> dict[str, Any]:
    """Calculate conclusions from data and save charts with honest source labels."""
    directory = ROOT / "reports/figures"
    directory.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titleweight": "bold", "figure.facecolor": "white"})
    monthly = fact.assign(month_start=fact.event_date.dt.to_period("M").dt.to_timestamp()).groupby("month_start", as_index=False).agg(net_sales_cents=("net_sales_cents", "sum"), profit_cents=("profit_cents", "sum"))
    regional = fact.groupby("region_key", as_index=False).agg(net_sales_cents=("net_sales_cents", "sum"), profit_cents=("profit_cents", "sum"))
    regional = regional.merge(dimensions["dim_region"], on="region_key", validate="one_to_one")
    regional["gross_margin"] = regional.profit_cents / regional.net_sales_cents
    # Shares use the calibration quarter, not an unmatched whole-history period.
    quarter_fact = fact.loc[fact.event_date.between("2026-07-01", "2026-09-30")]
    quarter_sales = quarter_fact.groupby("region_key").net_sales_cents.sum()
    regional["calibration_quarter_share"] = regional.region_key.map(quarter_sales) / quarter_sales.sum()
    regional["share_difference_pp"] = 100 * (regional.calibration_quarter_share - regional.benchmark_share)
    categories = fact.merge(dimensions["dim_product"][["product_key", "category"]], on="product_key", validate="many_to_one").groupby("category", as_index=False).agg(net_sales_cents=("net_sales_cents", "sum"), profit_cents=("profit_cents", "sum"))
    categories["gross_margin"] = categories.profit_cents / categories.net_sales_cents
    segments = rfm.groupby("segment", as_index=False).agg(customers=("customer_key", "count"), monetary_cents=("monetary_cents", "sum"))
    for name, frame in {"monthly_performance": monthly, "regional_performance": regional, "category_performance": categories, "segment_performance": segments}.items():
        write_csv(frame, ROOT / "reports" / f"{name}.csv")
    expected = []
    for scope, metrics in scopes.items():
        for metric, value in metrics.items():
            if metric.endswith("_cents"):
                display = None if value is None else value / 100
                unit = "NZD"
            else:
                display, unit = value, "ratio" if metric in ["gross_margin", "repeat_purchase_rate", "return_unit_rate"] else "NZD" if metric.endswith("nzd") else "count"
            expected.append({"scope": scope, "metric": metric, "exact_value": value, "display_value": display, "unit": unit})
    write_csv(pd.DataFrame(expected), ROOT / "reports/expected_values.csv")
    write_json(ROOT / "reports/metrics.json", scopes)
    write_json(ROOT / "reports/statistics.json", statistics)

    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.plot(monthly.month_start, monthly.net_sales_cents / 100, color=COLOURS[0], lw=2.3, label="Net sales")
    ax.plot(monthly.month_start, monthly.profit_cents / 100, color=COLOURS[1], lw=2.3, label="Gross profit")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, position: f"${value/1e6:.1f}m"))
    ax.set(title="Sales and gross profit follow different paths", ylabel="NZD excluding GST", xlabel="Month")
    ax.legend(frameon=False, ncol=2)
    ax.grid(axis="y", alpha=0.15)
    fig.text(0.01, 0.01, "Synthetic retailer. Returns recognised on their event date.", fontsize=9, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(directory / "monthly_sales_profit.png", dpi=160)
    plt.close(fig)
    ordered = categories.sort_values("gross_margin")
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.barh(ordered.category, ordered.gross_margin * 100, color=COLOURS[1])
    for index, margin in enumerate(ordered.gross_margin):
        ax.text(margin * 100 + 0.6, index, f"{margin:.1%}", va="center")
    ax.set(xlabel="Gross margin (%)", title="Margin differs by product category", xlim=(0, max(ordered.gross_margin) * 115))
    fig.text(0.01, 0.01, "Synthetic price, cost and promotion assumptions; not NZ industry margin estimates.", fontsize=9, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(directory / "category_margin.png", dpi=160)
    plt.close(fig)
    ordered_regions = regional.sort_values("net_sales_cents")
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(ordered_regions.region_name, ordered_regions.net_sales_cents / 100, color=COLOURS[0])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, position: f"${value/1e6:.1f}m"))
    ax.set(title="Auckland leads the simulated sales footprint", xlabel="Net sales, NZD excluding GST")
    fig.text(0.01, 0.01, "Synthetic retailer; regional allocation informed by Stats NZ core retail sales.", fontsize=9, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(directory / "regional_sales.png", dpi=160)
    plt.close(fig)
    pivot = benchmarks["benchmark_monthly"].pivot(index="month_start", columns="sector", values="value_nzd")
    target = 0.8 * pivot.Durables / pivot.Durables.mean() + 0.2 * pivot.Apparel / pivot.Apparel.mean()
    monthly["benchmark_shape"] = monthly.month_start.dt.strftime("%Y-%m-%d").map(target)
    monthly["retailer_index"] = monthly.net_sales_cents / monthly.net_sales_cents.mean() * 100
    monthly["benchmark_index"] = monthly.benchmark_shape / monthly.benchmark_shape.mean() * 100
    correlation = float(np.corrcoef(monthly.retailer_index, monthly.benchmark_index)[0, 1])
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.plot(monthly.month_start, monthly.retailer_index, label="Synthetic net sales", color=COLOURS[0], lw=2)
    ax.plot(monthly.month_start, monthly.benchmark_index, label="Weighted card-spending pattern", color=COLOURS[2], lw=2)
    ax.set(title="Benchmark comparison: monthly pattern, not market share", ylabel="Period mean = 100", xlabel="Month")
    ax.legend(frameon=False, ncol=2)
    fig.text(0.01, 0.01, "Stats NZ actual ECT Durables/Apparel, weights 80%/20%. Generation uses these inputs; this is not out-of-sample validation.", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(directory / "benchmark_comparison.png", dpi=160)
    plt.close(fig)
    write_csv(monthly, ROOT / "reports/benchmark_comparison.csv")
    top_region = regional.sort_values("net_sales_cents", ascending=False).iloc[0]
    lowest_margin = categories.sort_values("gross_margin").iloc[0]
    growth = scopes["FY2027 YTD"]["net_sales_cents"] / scopes["FY2026 comparable YTD"]["net_sales_cents"] - 1
    insights = {"top_region": str(top_region.region_name), "top_region_sales_cents": int(top_region.net_sales_cents),
                "top_region_share": float(top_region.net_sales_cents / fact.net_sales_cents.sum()),
                "lowest_margin_category": str(lowest_margin.category), "lowest_category_margin": float(lowest_margin.gross_margin),
                "fiscal_ytd_yoy_growth": float(growth), "benchmark_monthly_correlation": correlation,
                "regional_share_mean_absolute_error_pp": float(regional.share_difference_pp.abs().mean()),
                "rfm_segments": dict(zip(segments.segment, segments.customers.astype(int)))}
    write_json(ROOT / "reports/insights.json", insights)
    return insights
