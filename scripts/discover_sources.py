"""Inspect official release downloads; never execute downloaded content."""
from html import unescape
from pathlib import Path
import json
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
RELEASES = {
    "retail_trade": "https://www.stats.govt.nz/information-releases/retail-trade-survey-september-2026-quarter/",
    "electronic_cards": "https://www.stats.govt.nz/information-releases/electronic-card-transactions-october-2026/",
}

if __name__ == "__main__":
    destination = ROOT / "data" / "raw" / "research"
    destination.mkdir(parents=True, exist_ok=True)
    discovered = {}
    for name, url in RELEASES.items():
        request = urllib.request.Request(url, headers={"User-Agent": "NZRetailPortfolio/1.0"})
        with urllib.request.urlopen(request, timeout=60) as response:
            text = response.read().decode("utf-8")
        (destination / f"{name}.html").write_text(text, encoding="utf-8")
        decoded = unescape(text).replace("\\/", "/")
        matches = sorted(set(re.findall(r'(?:https://[^\s\"<>]+|/assets/[^\s\"<>]+)\.(?:zip|csv|xlsx)', decoded)))
        discovered[name] = {"release": url, "downloads": matches}
        print(name, json.dumps(matches, indent=2))
        if not matches:
            for match in re.finditer(r"(?i)(?:\.zip|csv|download)", decoded):
                print(decoded[max(0, match.start()-120):match.end()+220])
    (destination / "downloads.json").write_text(json.dumps(discovered, indent=2), encoding="utf-8")
