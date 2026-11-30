"""Download official public archives and inspect their tabular schema."""
from pathlib import Path
import hashlib
import io
import json
import urllib.request
import zipfile
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    """Save original archive bytes and report series labels without rewriting them."""
    raw = ROOT / "data" / "raw"
    sources = json.loads((raw / "research" / "downloads.json").read_text(encoding="utf-8"))
    manifest = []
    for name, source in sources.items():
        path = next(p for p in source["downloads"] if p.endswith(".zip"))
        url = "https://www.stats.govt.nz" + path
        with urllib.request.urlopen(url, timeout=60) as response:
            payload = response.read()
        (raw / f"{name}.zip").write_bytes(payload)
        archive = zipfile.ZipFile(io.BytesIO(payload))
        print(name, "bytes", len(payload), "sha256", hashlib.sha256(payload).hexdigest())
        members = []
        for member in archive.namelist():
            if member.lower().endswith(".csv"):
                frame = pd.read_csv(archive.open(member), dtype={"Period": str})
                members.append({"name": member, "rows": len(frame), "columns": list(frame.columns)})
                frame.to_csv(raw / f"{name}_{len(members)}.csv", index=False)
                print(member, frame.shape, list(frame.columns))
                print(frame.head(2).to_string(index=False))
                print(frame[[c for c in frame if "title" in c.lower() or c in ["Group", "Series_reference"]]].drop_duplicates().head(25).to_string(index=False))
        manifest.append({"name": name, "release_url": source["release"], "download_url": url,
                         "sha256": hashlib.sha256(payload).hexdigest(), "bytes": len(payload),
                         "retrieved_date_nz": "29/11/2026", "licence": "CC BY 4.0",
                         "licence_url": "https://www.stats.govt.nz/about-us/copyright/", "members": members})
    (ROOT / "config").mkdir(exist_ok=True)
    (ROOT / "config" / "sources.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
