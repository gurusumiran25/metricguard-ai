import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POWER_BI = ROOT / "powerbi"


def test_power_bi_theme_is_valid_and_has_status_colors():
    theme = json.loads((POWER_BI / "MetricGuard_Theme.json").read_text(encoding="utf-8"))

    assert theme["name"] == "MetricGuard AI"
    assert len(theme["dataColors"]) >= 4
    assert theme["good"]
    assert theme["neutral"]
    assert theme["bad"]


def test_power_bi_measure_pack_contains_batch_safe_kpis():
    measures = (POWER_BI / "MetricGuard_Measures.dax").read_text(encoding="utf-8")

    for measure in (
        "Net Revenue =",
        "Gross Order Value =",
        "Orders Placed =",
        "Completed Orders =",
        "Average Order Value =",
        "Payment Failure Rate =",
        "Session Conversion Rate =",
        "Trust Score =",
        "Failed Quality Checks =",
        "Open Incidents =",
    ):
        assert measure in measures

    assert "SUMX ( VALUES ( KPI[batch_id] )" in measures
    assert "HASONEVALUE ( KPI[batch_id] )" in measures


def test_power_bi_report_does_not_claim_a_desktop_validated_pbix():
    guide = (POWER_BI / "README.md").read_text(encoding="utf-8")
    specification = (ROOT / "docs" / "POWER_BI_REPORT_SPEC.md").read_text(encoding="utf-8")

    assert "authored, source-controlled Power BI Project (PBIP)" in guide
    assert "not yet a Power BI Desktop-validated PBIX" in guide
    assert (POWER_BI / "MetricGuard_AI.pbip").is_file()
    assert "source-controlled PBIP scaffold exists" in specification
    assert "must still be completed and tested" in specification

def test_power_bi_project_structure_validator_is_in_ci():
    validator = (ROOT / "scripts" / "validate_powerbi_project.py").read_text(encoding="utf-8")
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")

    assert "EXPECTED_TABLES" in validator
    assert "EXPECTED_PAGES" in validator
    assert "crossFilteringBehavior" in validator
    assert '"oneDirection"' in validator
    assert '"fromCardinality"' in validator
    assert '"toCardinality"' in validator
    assert "python scripts/validate_powerbi_project.py" in workflow



def test_power_bi_model_contract_matches_dbt_and_postgres_sources():
    """Catch report/model drift before a PBIX is authored in Power BI Desktop."""
    import re

    mart_root = ROOT / "analytics" / "dbt" / "models" / "marts"
    kpi_sql = (mart_root / "mart_daily_kpis.sql").read_text(encoding="utf-8")
    category_sql = (mart_root / "mart_sales_by_category.sql").read_text(encoding="utf-8")
    city_sql = (mart_root / "mart_sales_by_city.sql").read_text(encoding="utf-8")
    trust_schema = (ROOT / "sql" / "002_trust_incident_schema.sql").read_text(encoding="utf-8")
    measures = (POWER_BI / "MetricGuard_Measures.dax").read_text(encoding="utf-8")

    word = chr(92) + "b"
    kpi_columns = set(re.findall(word + r"as\s+([a-z][a-z0-9_]*)", kpi_sql, re.IGNORECASE))
    referenced_kpi_columns = set(re.findall(r"KPI\[([a-z][a-z0-9_]*)\]", measures))
    assert referenced_kpi_columns <= kpi_columns | {"batch_id"}

    for column in ("completed_orders", "gross_order_value"):
        assert re.search(word + rf"as\s+{column}" + word, category_sql, re.IGNORECASE)
        assert re.search(word + rf"as\s+{column}" + word, city_sql, re.IGNORECASE)

    for column in ("trust_score", "trust_state", "passed", "status", "batch_id"):
        assert re.search(word + column + word, trust_schema, re.IGNORECASE)

    assert "successful_payment_amount" in kpi_sql
    assert "successful_refund_amount" in kpi_sql
    assert "successful_payment_amount, 0) - coalesce(r.successful_refund_amount, 0)" in kpi_sql


def test_power_bi_spec_uses_canonical_measures_without_stale_definitions():
    specification = (ROOT / "docs" / "POWER_BI_REPORT_SPEC.md").read_text(encoding="utf-8")

    assert "powerbi/MetricGuard_Measures.dax" in specification
    assert "Session Conversion Rate" in specification
    assert "Conversion Rate =" not in specification
    assert "HASONEVALUE(KPI[batch_id])" in specification
    assert "Do not replace this with a simple" in specification


def test_power_bi_source_validator_is_read_only_and_checks_reconciliation():
    validator = (ROOT / "scripts" / "validate_powerbi_sources.py").read_text(encoding="utf-8")

    assert "def validate_batch(batch_id: int)" in validator
    assert "successful_payment_amount" in validator
    assert "successful_refund_amount" in validator
    assert "duplicate_keys" in validator
    assert "quality.evaluation_runs" in validator
    assert "quality.check_results" in validator
    assert "incidents.incident_records" in validator
    assert "INSERT " not in validator.upper()
    assert "UPDATE " not in validator.upper()
    assert "DELETE " not in validator.upper()
    assert "json.dumps(result, indent=2, default=str)" in validator


def test_power_bi_source_validator_runs_in_database_integration_ci():
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")

    assert "Reconcile Power BI sources against live PostgreSQL batch" in workflow
    assert "python scripts/validate_powerbi_sources.py --batch-id 1" in workflow


def test_every_dax_source_column_exists_in_its_backing_model():
    """Validate all qualified DAX column references, not only KPI columns."""
    import re

    measures = (POWER_BI / "MetricGuard_Measures.dax").read_text(encoding="utf-8")
    mart_root = ROOT / "analytics" / "dbt" / "models" / "marts"
    kpi_sql = (mart_root / "mart_daily_kpis.sql").read_text(encoding="utf-8")
    category_sql = (mart_root / "mart_sales_by_category.sql").read_text(encoding="utf-8")
    trust_schema = (ROOT / "sql" / "002_trust_incident_schema.sql").read_text(encoding="utf-8")

    source_sql = {
        "KPI": kpi_sql,
        "Category Sales": category_sql,
        "Evaluations": trust_schema,
        "Checks": trust_schema,
        "Incidents": trust_schema,
    }
    references = re.findall(
        r"\b(KPI|Category Sales|Evaluations|Checks|Incidents)\[([a-z][a-z0-9_]*)\]",
        measures,
    )

    assert references, "Expected qualified source-column references in the DAX pack"
    for table, column in references:
        assert re.search(r"\b" + re.escape(column) + r"\b", source_sql[table], re.IGNORECASE), (
            f"DAX references missing source column {table}[{column}]"
        )


def test_power_bi_visual_projections_resolve_to_real_model_fields():
    import importlib.util

    validator_path = ROOT / "scripts" / "validate_powerbi_project.py"
    spec = importlib.util.spec_from_file_location("validate_powerbi_project", validator_path)
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)

    table_tmdl = (
        POWER_BI / "MetricGuard_AI.SemanticModel" / "definition" / "tables" / "MetricGuardTables.tmdl"
    ).read_text(encoding="utf-8")
    model_fields = validator.parse_semantic_model_fields(table_tmdl)

    valid_measure = {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "KPI"}}, "Property": "Net Revenue"}},
        "queryRef": "KPI.Net Revenue",
    }
    valid_column = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Incidents"}}, "Property": "title"}},
        "queryRef": "Incidents.title",
    }
    invalid_column = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Incidents"}}, "Property": "missing_field"}},
        "queryRef": "Incidents.missing_field",
    }
    invalid_measure = {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "KPI"}}, "Property": "Missing Measure"}},
        "queryRef": "KPI.Missing Measure",
    }
    mismatched_ref = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": "Checks"}}, "Property": "passed"}},
        "queryRef": "Incidents.passed",
    }

    assert validator.validate_visual_projection(valid_measure, model_fields) is None
    assert validator.validate_visual_projection(valid_column, model_fields) is None
    assert "unknown column" in validator.validate_visual_projection(invalid_column, model_fields)
    assert "unknown measure" in validator.validate_visual_projection(invalid_measure, model_fields)
    assert "does not match" in validator.validate_visual_projection(mismatched_ref, model_fields)


def test_power_bi_project_validator_checks_visual_field_bindings():
    validator = (ROOT / "scripts" / "validate_powerbi_project.py").read_text(encoding="utf-8")

    assert "parse_semantic_model_fields" in validator
    assert "validate_visual_projection" in validator
    assert "unknown semantic-model table" in validator
    assert "does not match" in validator


def test_power_bi_relationship_endpoints_resolve_to_model_columns():
    import importlib.util

    validator_path = ROOT / "scripts" / "validate_powerbi_project.py"
    spec = importlib.util.spec_from_file_location("validate_powerbi_project", validator_path)
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    table_tmdl = (
        POWER_BI / "MetricGuard_AI.SemanticModel" / "definition" / "tables" / "MetricGuardTables.tmdl"
    ).read_text(encoding="utf-8")
    fields = validator.parse_semantic_model_fields(table_tmdl)

    assert validator.validate_relationship_endpoint("KPI.batch_id", fields) is None
    assert validator.validate_relationship_endpoint("'Category Sales'.batch_id", fields) is None
    assert "unknown relationship table" in validator.validate_relationship_endpoint("Ghost.batch_id", fields)
    assert "unknown relationship column" in validator.validate_relationship_endpoint("KPI.missing_key", fields)
    assert "invalid relationship endpoint" in validator.validate_relationship_endpoint("KPI", fields)




def test_power_bi_relationships_put_many_side_first_and_unique_side_second():
    """Power BI relationship From is the many side; To is the one side."""
    relationships = (
        POWER_BI / "MetricGuard_AI.SemanticModel" / "definition" / "relationships.tmdl"
    ).read_text(encoding="utf-8")
    expected = {
        "KPI_CategorySales": ("'Category Sales'.batch_id", "KPI.batch_id"),
        "KPI_CitySales": ("'City Sales'.batch_id", "KPI.batch_id"),
        "KPI_Orders": ("Orders.batch_id", "KPI.batch_id"),
        "KPI_Payments": ("Payments.batch_id", "KPI.batch_id"),
        "KPI_Refunds": ("Refunds.batch_id", "KPI.batch_id"),
        "KPI_Evaluations": ("Evaluations.batch_id", "KPI.batch_id"),
        "Evaluations_Checks": ("Checks.evaluation_id", "Evaluations.evaluation_id"),
        "KPI_Incidents": ("Incidents.batch_id", "KPI.batch_id"),
    }
    blocks = []
    name = None
    props = {}
    for line in relationships.splitlines():
        if line.startswith("relationship "):
            if name is not None:
                blocks.append((name, props))
            name = line.removeprefix("relationship ").strip()
            props = {}
        elif name is not None and ": " in line:
            key, value = line.strip().split(": ", 1)
            props[key] = value
    if name is not None:
        blocks.append((name, props))
    assert {item[0] for item in blocks} == set(expected)
    for relationship_name, properties in blocks:
        assert properties["fromColumn"] == expected[relationship_name][0]
        assert properties["toColumn"] == expected[relationship_name][1]
        assert properties["fromCardinality"] == "many"
        assert properties["toCardinality"] == "one"
        assert properties["crossFilteringBehavior"] == "oneDirection"
