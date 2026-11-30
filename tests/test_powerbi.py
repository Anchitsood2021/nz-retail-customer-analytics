"""Validate native file schemas and model references; Desktop checks are separate."""
import json
import shutil

import pytest

from jsonschema import Draft7Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT7

from src.utils import ROOT
from src.pbir_validation import validate_report_package


@pytest.fixture
def report_copy(tmp_path):
    target = tmp_path / 'NZRetail.Report'
    shutil.copytree(ROOT / 'powerbi/NZRetail.Report', target, ignore=shutil.ignore_patterns('.pbi'))
    version = target / 'definition/version.json'
    data = json.loads(version.read_text())
    data['version'] = '2.0.0'
    version.write_text(json.dumps(data), encoding='utf-8')
    return target


def test_report_package_has_supported_version_and_discoverable_pages():
    result = validate_report_package(ROOT / 'powerbi/NZRetail.Report')
    assert result['pages'] == ['Executive', 'Regions', 'Customers', 'RegionDetail', 'MarginTooltip']
    assert result['visual_count'] == 38
    assert result['visible_pages'] == ['Executive', 'Regions', 'Customers']


def test_reject_wrapper_version_used_as_definition_version(report_copy):
    path = report_copy / 'definition/version.json'
    data = json.loads(path.read_text())
    data['version'] = '4.0.0'
    path.write_text(json.dumps(data), encoding='utf-8')
    with pytest.raises(ValueError, match='Unsupported PBIR definition version'):
        validate_report_package(report_copy)


def test_reject_missing_page_file(report_copy):
    (report_copy / 'definition/pages/Executive/page.json').unlink()
    with pytest.raises(ValueError, match='Page index and discoverable page folders differ'):
        validate_report_package(report_copy)


def test_reject_empty_page_order(report_copy):
    path = report_copy / 'definition/pages/pages.json'
    data = json.loads(path.read_text())
    data['pageOrder'] = []
    path.write_text(json.dumps(data), encoding='utf-8')
    with pytest.raises(ValueError, match='at least one page'):
        validate_report_package(report_copy)


def test_reject_unresolved_active_page(report_copy):
    path = report_copy / 'definition/pages/pages.json'
    data = json.loads(path.read_text())
    data['activePageName'] = 'MissingPage'
    path.write_text(json.dumps(data), encoding='utf-8')
    with pytest.raises(ValueError, match='active page must resolve'):
        validate_report_package(report_copy)


def test_native_report_json_matches_microsoft_schemas():
    schemas = json.loads((ROOT / "tests/schemas/microsoft_pbir_schemas.json").read_text())
    unavailable = json.loads((ROOT / "tests/schemas/unavailable_microsoft_schemas.json").read_text())
    registry = Registry().with_resources((url, Resource.from_contents(schema, default_specification=DRAFT7)) for url, schema in schemas.items())
    checked = 0
    for path in (ROOT / "powerbi").rglob("*"):
        if path.suffix in [".json", ".pbip", ".pbir", ".pbism"] and ".pbi" not in path.parts:
            document = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(document, dict) and "$schema" in document:
                url = document["$schema"]
                if url not in schemas:
                    assert unavailable.get(url, {}).get("http_status") == 404, f"Unreviewed schema: {url}"
                    continue
                errors = list(Draft7Validator(schemas[url], registry=registry).iter_errors(document))
                assert not errors, f"{path.name}: " + "; ".join(error.message for error in errors)
                checked += 1
    assert checked >= 29


def test_all_saved_schema_versions_are_publicly_available():
    schemas = json.loads((ROOT / "tests/schemas/microsoft_pbir_schemas.json").read_text())
    missing = set()
    for path in (ROOT / "powerbi").rglob("*"):
        if path.suffix in {".json", ".pbip", ".pbir", ".pbism"} and ".pbi" not in path.parts:
            document = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(document, dict) and "$schema" in document and document["$schema"] not in schemas:
                missing.add(document["$schema"])
    if missing:
        pytest.xfail("Microsoft has not published these saved Desktop schemas; full declared-schema validation is unavailable: " + ", ".join(sorted(missing)))


def test_model_relationships_and_field_references():
    model = json.loads((ROOT / "powerbi/NZRetail.SemanticModel/model.bim").read_text())["model"]
    fields = {table["name"]: {column["name"] for column in table["columns"]} | {measure["name"] for measure in table.get("measures", [])} for table in model["tables"]}
    for relationship in model["relationships"]:
        assert relationship["fromColumn"] in fields[relationship["fromTable"]]
        assert relationship["toColumn"] in fields[relationship["toTable"]]
        # TOM omits properties with default values when Desktop saves model.bim.
        assert relationship.get("crossFilteringBehavior", "oneDirection") == "oneDirection"
    for path in (ROOT / "powerbi/NZRetail.Report/definition").rglob("visual.json"):
        document = json.loads(path.read_text())
        for role in document["visual"]["query"]["queryState"].values():
            for projection in role["projections"]:
                expression = next(iter(projection["field"].values()))
                assert expression["Property"] in fields[expression["Expression"]["SourceRef"]["Entity"]]


def test_security_mapping_does_not_grant_unknown_users():
    import pandas as pd
    security = pd.read_csv(ROOT / "data/processed/security_user_region.csv")
    assert security.loc[security.user_upn == "unknown@example.com"].empty
    assert set(security.loc[security.user_upn == "manager.region02@example.com", "region_key"]) == {2}
    assert set(security.loc[security.user_upn == "portfolio.admin@example.com", "region_key"]) == set(range(1, 17))


def test_visuals_have_alt_text_and_unique_tab_order():
    for page in (ROOT / "powerbi/NZRetail.Report/definition/pages").iterdir():
        if page.is_dir():
            orders = []
            for path in page.rglob("visual.json"):
                document = json.loads(path.read_text())
                orders.append(document["position"]["tabOrder"])
                assert document["visual"]["visualContainerObjects"]["general"][0]["properties"]["altText"]
            assert len(orders) == len(set(orders))
