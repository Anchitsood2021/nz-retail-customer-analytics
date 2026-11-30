"""Cache Microsoft's public PBIP/PBIR schemas for offline structural validation."""
from pathlib import Path
import json
from urllib.parse import urljoin, urldefrag
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://developer.microsoft.com/json-schemas/fabric/"
PATHS = [
    "pbip/pbipProperties/1.0.0/schema.json",
    "item/semanticModel/definitionProperties/1.0.0/schema.json",
    "item/report/definitionProperties/2.0.0/schema.json",
    "item/report/definition/versionMetadata/1.0.0/schema.json",
    "item/report/definition/report/1.0.0/schema.json",
    "item/report/definition/pagesMetadata/1.0.0/schema.json",
    "item/report/definition/page/2.0.0/schema.json",
    "item/report/definition/visualContainer/2.4.0/schema.json",
    "item/report/definition/bookmarksMetadata/1.0.0/schema.json",
    "item/report/definition/bookmark/1.0.0/schema.json",
]


def references(value):
    """Walk schema references without importing or executing downloaded code."""
    if isinstance(value, dict):
        if "$ref" in value:
            yield value["$ref"]
        for child in value.values():
            yield from references(child)
    elif isinstance(value, list):
        for child in value:
            yield from references(child)


def main():
    pending = [BASE + path for path in PATHS]
    cache = ROOT / "tests/schemas/microsoft_pbir_schemas.json"
    schemas = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    unavailable = {}
    # Desktop can save newer schema versions while preserving report behaviour.
    # Pin the actual saved versions too; never downgrade the user's report files.
    for path in (ROOT / "powerbi").rglob("*"):
        if path.suffix in {".json", ".pbip", ".pbir", ".pbism"} and ".pbi" not in path.parts:
            document = json.loads(path.read_text(encoding="utf-8-sig"))
            if isinstance(document, dict) and "$schema" in document:
                pending.append(document["$schema"])
    while pending:
        url = pending.pop(0)
        if url in schemas or url in unavailable:
            continue
        if not url.startswith("https://developer.microsoft.com/json-schemas/"):
            raise ValueError("Unexpected schema host")
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                schema = json.load(response)
        except urllib.error.HTTPError as error:
            if error.code != 404:
                raise
            unavailable[url] = {"http_status": 404, "reason": "The declared Microsoft schema URL is not publicly available."}
            print("unavailable (HTTP 404)", url)
            continue
        schemas[url] = schema
        print("cached", url)
        for reference in references(schema):
            absolute = urldefrag(urljoin(url, reference))[0]
            if absolute != url and absolute not in schemas:
                pending.append(absolute)
    directory = ROOT / "tests/schemas"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "microsoft_pbir_schemas.json").write_text(json.dumps(schemas, indent=2), encoding="utf-8")
    (directory / "unavailable_microsoft_schemas.json").write_text(json.dumps(unavailable, indent=2) + "\n", encoding="utf-8")
    print("Total schemas", len(schemas))


if __name__ == "__main__":
    main()
