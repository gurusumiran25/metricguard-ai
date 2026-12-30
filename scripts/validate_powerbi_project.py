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


def parse_semantic_model_fields(table_tmdl: str) -> dict[str, dict[str, set[str]]]:
    """Return real columns and measures declared under each TMDL table."""
    fields: dict[str, dict[str, set[str]]] = {}
    current_table: str | None = None
    for line in table_tmdl.splitlines():
        table_match = re.match(r"^table (.+)$", line)
        if table_match:
            current_table = table_match.group(1).strip().strip("'")
            fields[current_table] = {"columns": set(), "measures": set()}
            continue
        if current_table is None:
            continue
        column_match = re.match(r"^\tcolumn ([A-Za-z_][A-Za-z0-9_]*)$", line)
        measure_match = re.match(r"^\tmeasure '([^']+)'\s*=", line)
        if column_match:
            fields[current_table]["columns"].add(column_match.group(1))
        if measure_match:
            fields[current_table]["measures"].add(measure_match.group(1))
    return fields



def validate_relationship_endpoint(
    endpoint: str, model_fields: dict[str, dict[str, set[str]]]
) -> str | None:
    """Ensure a relationship endpoint resolves to a declared model column."""
    match = re.fullmatch(r"(?:'([^']+)'|([A-Za-z_][A-Za-z0-9_ ]*))\.([A-Za-z_][A-Za-z0-9_]*)", endpoint.strip())
    if not match:
        return f"invalid relationship endpoint {endpoint!r}"
    table = match.group(1) or match.group(2).strip()
    column = match.group(3)
    if table not in model_fields:
        return f"unknown relationship table {table!r}"
    if column not in model_fields[table]["columns"]:
        return f"unknown relationship column {table}[{column}]"
    return None

def validate_visual_projection(
    projection: dict, model_fields: dict[str, dict[str, set[str]]]
) -> str | None:
    """Ensure a report projection resolves to a declared model column or measure."""
    field = projection.get("field", {})
    field_kind = next((kind for kind in ("Column", "Measure") if kind in field), None)
    if field_kind is None or len(field) != 1:
        return "projection must reference exactly one Column or Measure"
    reference = field[field_kind]
    expression = reference.get("Expression", {}).get("SourceRef", {})
    table = expression.get("Entity")
    property_name = reference.get("Property")
    if not isinstance(table, str) or not isinstance(property_name, str):
        return "projection is missing a model table or property name"
    if table not in model_fields:
        return f"unknown semantic-model table {table!r}"
    field_set = "columns" if field_kind == "Column" else "measures"
    if property_name not in model_fields[table][field_set]:
        return f"unknown {field_kind.lower()} {table}[{property_name}]"
    expected_query_ref = f"{table}.{property_name}"
    if projection.get("queryRef") != expected_query_ref:
        return (
            f"queryRef {projection.get('queryRef')!r} does not match "
            f"the referenced field {expected_query_ref!r}"
        )
    return None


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
    model_fields = parse_semantic_model_fields(table_tmdl)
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
    assert table_tmdl.count("in\n\t\t\t\tJsonAsText") == 2
    assert table_tmdl.count("measure '") >= 14

    expected_relationships = {
        "KPI_CategorySales": ("'Category Sales'.batch_id", "KPI.batch_id"),
        "KPI_CitySales": ("'City Sales'.batch_id", "KPI.batch_id"),
        "KPI_Orders": ("Orders.batch_id", "KPI.batch_id"),
        "KPI_Payments": ("Payments.batch_id", "KPI.batch_id"),
        "KPI_Refunds": ("Refunds.batch_id", "KPI.batch_id"),
        "KPI_Evaluations": ("Evaluations.batch_id", "KPI.batch_id"),
        "Evaluations_Checks": ("Checks.evaluation_id", "Evaluations.evaluation_id"),
        "KPI_Incidents": ("Incidents.batch_id", "KPI.batch_id"),
    }
    relationship_blocks = []
    current_name = None
    current_properties = {}
    for line in relationships.splitlines():
        if line.startswith("relationship "):
            if current_name is not None:
                relationship_blocks.append((current_name, current_properties))
            current_name = line.removeprefix("relationship ").strip()
            current_properties = {}
        elif current_name is not None and ": " in line:
            key, value = line.strip().split(": ", 1)
            current_properties[key] = value
    if current_name is not None:
        relationship_blocks.append((current_name, current_properties))
    assert {name for name, _ in relationship_blocks} == set(expected_relationships)
    assert len(relationship_blocks) == len(expected_relationships)
    for name, properties in relationship_blocks:
        expected_from, expected_to = expected_relationships[name]
        assert properties.get("fromColumn") == expected_from, f"{name}: incorrect many-side endpoint"
        assert properties.get("toColumn") == expected_to, f"{name}: incorrect one-side endpoint"
        assert properties.get("fromCardinality") == "many", f"{name}: from side must be many"
        assert properties.get("toCardinality") == "one", f"{name}: to side must be one"
        assert properties.get("crossFilteringBehavior") == "oneDirection", f"{name}: expected single direction"
        for endpoint in (properties["fromColumn"], properties["toColumn"]):
            error = validate_relationship_endpoint(endpoint, model_fields)
            assert error is None, error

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
                    error = validate_visual_projection(projection, model_fields)
                    assert error is None, f"{visual_path.relative_to(ROOT)}: {error}"

    visual_count = sum(len(list((REPORT / f"definition/pages/{page_id}/visuals").glob("*/visual.json"))) for page_id in EXPECTED_PAGES)
    assert visual_count == 15, f"Expected 15 authored visuals, found {visual_count}"

    print(
        "Power BI PBIP structure verified: 9 model tables, 9 M partitions, "
        "14+ measures, 8 single-direction relationships, 4 pages, and 15 data-bound visuals. "
        "Desktop rendering/refresh remains an external acceptance check."
    )


if __name__ == "__main__":
    main()
