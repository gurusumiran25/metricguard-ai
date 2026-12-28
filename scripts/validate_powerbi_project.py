"""Validate the source-controlled MetricGuard Power BI project scaffold.

This is a structural contract check. It does not replace opening, refreshing,
or rendering the project in Power BI Desktop.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POWERBI = ROOT / "powerbi"
PROJECT = POWERBI / "MetricGuard_AI"
MODEL = POWERBI / "MetricGuard_AI.SemanticModel"
REPORT = POWERBI / "MetricGuard_AI.Report"
EXPECTED_TABLES = {
    "KPI", "Category Sales", "City Sales", "Orders", "Payments",
    "Refunds", "Evaluations", "Checks", "Incidents",
}
EXPECTED_PAGES = {
    "executive_overview": "Executive Overview",
    "sales_performance": "Sales Performance",
    "data_trust": "Data Trust",
    "incident_operations": "Incident Operations",
}


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise AssertionError(f"{path.relative_to(ROOT)} must contain a JSON object")
    return value


def main() -> None:
    entry = load_json(POWERBI / "MetricGuard_AI.pbip")
    assert entry.get("version") == "1.0"
    assert entry["artifacts"][0]["report"]["path"] == "MetricGuard_AI.Report"

    model_meta = load_json(MODEL / "definition.pbism")
    assert model_meta.get("version") == "4.2"
    report_binding = load_json(REPORT / "definition.pbir")
    assert report_binding.get("version") == "4.0"
    assert report_binding["datasetReference"]["byPath"]["path"] == "../MetricGuard_AI.SemanticModel"

    model_tmdl = (MODEL / "definition/model.tmdl").read_text(encoding="utf-8")
    table_file = MODEL / "definition/tables/MetricGuardTables.tmdl"
    table_tmdl = table_file.read_text(encoding="utf-8")
    relationships = (MODEL / "definition/relationships.tmdl").read_text(encoding="utf-8")
    declared = {
        name.strip().strip("'")
        for name in re.findall(r"(?m)^table (.+)$", table_tmdl)
    }
    assert declared == EXPECTED_TABLES, f"Unexpected model tables: {sorted(declared)}"
    for name in EXPECTED_TABLES:
        ref = f"ref table {name}" if " " not in name else f"ref table '{name}'"
        assert ref in model_tmdl, f"Missing model reference: {name}"

    partitions = re.findall(r"(?m)^\tpartition (.+?) = m$", table_tmdl)
    assert len(partitions) == len(EXPECTED_TABLES), f"Expected 9 M partitions, found {len(partitions)}"
    assert 'PostgreSQL.Database("localhost:5432", "metricguard")' in table_tmdl
    assert "in\n\t\t\t\t, JsonAsText" not in table_tmdl
    assert table_tmdl.count("JsonAsText = Table.TransformColumns") == 2
    assert table_tmdl.count("in\\n\\t\\t\\t\\tJsonAsText") == 2
    assert table_tmdl.count("measure '") >= 14

    expected_relationships = {
        "KPI_CategorySales", "KPI_CitySales", "KPI_Orders", "KPI_Payments",
        "KPI_Refunds", "KPI_Evaluations", "Evaluations_Checks", "KPI_Incidents",
    }
    actual_relationships = set(re.findall(r"(?m)^relationship (.+)$", relationships))
    assert actual_relationships == expected_relationships
    assert relationships.count("crossFilteringBehavior: oneDirection") == 8

    pages_meta = load_json(REPORT / "definition/pages/pages.json")
    assert set(pages_meta["pageOrder"]) == set(EXPECTED_PAGES)
    for page_id, display_name in EXPECTED_PAGES.items():
        page = load_json(REPORT / f"definition/pages/{page_id}/page.json")
        assert page["name"] == page_id
        assert page["displayName"] == display_name
        assert page["width"] == 1280 and page["height"] == 720
        visual_files = sorted((REPORT / f"definition/pages/{page_id}/visuals").glob("*/visual.json"))
        assert visual_files, f"No report visuals found for {page_id}"
        for visual_path in visual_files:
            visual = load_json(visual_path)
            assert visual.get("$schema", "").endswith("/visualContainer/2.4.0/schema.json")
            assert visual.get("name") == visual_path.parent.name
            assert visual.get("visual", {}).get("visualType"), f"Missing visual type: {visual_path}"
            for role in visual.get("visual", {}).get("query", {}).get("queryState", {}).values():
                for projection in role.get("projections", []):
                    assert "field" in projection and "queryRef" in projection

    visual_count = sum(len(list((REPORT / f"definition/pages/{page_id}/visuals").glob("*/visual.json"))) for page_id in EXPECTED_PAGES)
    assert visual_count == 15, f"Expected 15 authored visuals, found {visual_count}"

    print(
        "Power BI PBIP structure verified: 9 model tables, 9 M partitions, "
        "14+ measures, 8 single-direction relationships, 4 pages, and 15 data-bound visuals. "
        "Desktop rendering/refresh remains an external acceptance check."
    )


if __name__ == "__main__":
    main()
