"""Verify frozen public-data extracts and optionally re-download their originals."""
from __future__ import annotations

import hashlib
import io
import json
import logging
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd
import requests

from src.utils import ROOT, sha256, write_csv, write_json


def extract_benchmarks(raw: Path) -> dict[str, pd.DataFrame]:
    """Select explicitly named actual series, retaining units and source IDs."""
    def read_archive(name: str) -> pd.DataFrame:
        with zipfile.ZipFile(raw / f"{name}.zip") as archive:
            member = next(n for n in archive.namelist() if n.endswith(".csv"))
            return pd.read_csv(archive.open(member), dtype={"Period": str})

    ect = read_archive("electronic_cards")
    rtt = read_archive("retail_trade")
    monthly = ect.loc[ect.Series_reference.isin(["ECTM.S1GA2", "ECTM.S1GA5"])].copy()
    monthly["month_start"] = pd.to_datetime(monthly.Period + ".01", format="%Y.%m.%d")
    monthly = monthly.loc[monthly.month_start.between("2023-04-01", "2026-09-01")]
    monthly["sector"] = monthly.Series_title_2
    monthly["value_nzd"] = (monthly.Data_value * 10 ** monthly.Magnitude).round().astype("int64")
    monthly["gst_basis"] = "inclusive"
    monthly["adjustment"] = "actual"
    monthly = monthly[["Series_reference", "month_start", "sector", "value_nzd", "gst_basis", "adjustment"]].sort_values(["sector", "month_start"])
    regional_ids = [f"RTTQ.SF1R{letter}CA" for letter in "ABCDEFGHIJKLMNOP"]
    regional = rtt.loc[rtt.Series_reference.isin(regional_ids) & (rtt.Period == "2026.09")].copy()
    regional["region_key"] = regional.Series_reference.str[9].map({letter: i + 1 for i, letter in enumerate("ABCDEFGHIJKLMNOP")})
    regional["region_name"] = regional.Series_title_2
    regional["quarter_end"] = "2026-09-30"
    regional["value_nzd"] = (regional.Data_value * 10 ** regional.Magnitude).round().astype("int64")
    regional["gst_basis"] = "exclusive"
    regional = regional[["Series_reference", "region_key", "region_name", "quarter_end", "value_nzd", "gst_basis"]].sort_values("region_key")
    quarter = rtt.loc[(rtt.Series_reference == "RTTQ.SF11CA") & rtt.Period.between("2023.06", "2026.09")].copy()
    quarter["quarter_end"] = pd.to_datetime(quarter.Period + ".01", format="%Y.%m.%d") + pd.offsets.MonthEnd(0)
    quarter["value_nzd"] = (quarter.Data_value * 10 ** quarter.Magnitude).round().astype("int64")
    quarter["gst_basis"] = "exclusive"
    quarter = quarter[["Series_reference", "quarter_end", "value_nzd", "gst_basis"]].sort_values("quarter_end")
    if monthly.duplicated(["sector", "month_start"]).any():
        raise ValueError("Duplicate benchmark month: preserve Period as text, especially October .10.")
    if len(monthly) != 84 or len(regional) != 16 or len(quarter) != 14 or regional.region_key.isna().any():
        raise ValueError(f"Unexpected source coverage: monthly={len(monthly)}, regional={len(regional)}, quarters={len(quarter)}")
    return {"benchmark_monthly": monthly, "benchmark_regions": regional, "benchmark_quarterly": quarter}


def freeze_extracts() -> None:
    """Create the reviewed, small source snapshot and record content hashes."""
    frames = extract_benchmarks(ROOT / "data/raw")
    hashes = {}
    for name, frame in frames.items():
        path = ROOT / "data/sample" / f"{name}.csv"
        write_csv(frame, path)
        hashes[name] = {"sha256": sha256(path), "rows": len(frame)}
    write_json(ROOT / "config/benchmark_extracts.json", hashes)


def load_benchmarks() -> dict[str, pd.DataFrame]:
    """Fail clearly if a committed input is missing or has changed."""
    manifest = json.loads((ROOT / "config/benchmark_extracts.json").read_text(encoding="utf-8"))
    frames = {}
    for name, entry in manifest.items():
        path = ROOT / "data/sample" / f"{name}.csv"
        if sha256(path) != entry["sha256"]:
            raise ValueError(f"Benchmark hash mismatch: {path.name}. Review the changed input before using it.")
        frames[name] = pd.read_csv(path)
        if len(frames[name]) != entry["rows"]:
            raise ValueError(f"Benchmark row count mismatch: {name}")
    logging.info("Verified benchmark extracts: %s", {name: len(frame) for name, frame in frames.items()})
    return frames


def download_originals() -> list[dict[str, Any]]:
    """Download pinned releases with TLS, timeouts and SHA-256 checks.

    A changed historic release is an explicit failure, never a silent new input.
    Files inside ZIPs are read in memory; archive paths are not extracted to disk.
    """
    manifest = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
    raw = ROOT / "data/raw"
    raw.mkdir(parents=True, exist_ok=True)
    for source in manifest:
        response = requests.get(source["download_url"], timeout=(10, 60))
        response.raise_for_status()
        if hashlib.sha256(response.content).hexdigest() != source["sha256"]:
            raise ValueError(f"Source changed: {source['name']}; inspect revisions and deliberately re-pin.")
        (raw / (source["name"] + ".zip")).write_bytes(response.content)
        archive = zipfile.ZipFile(io.BytesIO(response.content))
        for index, member in enumerate(source["members"], 1):
            frame = pd.read_csv(archive.open(member["name"]), dtype={"Period": str})
            if len(frame) != member["rows"]:
                raise ValueError("Downloaded source row count differs from manifest")
            write_csv(frame, raw / f"{source['name']}_{index}.csv")
        logging.info("Downloaded %s: %s bytes; SHA-256 matches", source["name"], len(response.content))
    return manifest
