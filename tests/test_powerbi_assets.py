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


def test_power_bi_starter_kit_does_not_claim_a_finished_pbix():
    guide = (POWER_BI / "README.md").read_text(encoding="utf-8")
    specification = (ROOT / "docs" / "POWER_BI_REPORT_SPEC.md").read_text(encoding="utf-8")

    assert "not a PBIX/PBIP" in guide
    assert "PBIX file" in specification
    assert "must still be created and tested" in specification



def test_power_bi_model_contract_matches_dbt_and_postgres_sources():
    """Catch report/model drift before a PBIX is authored in Power BI Desktop."""
    import re

    mart_root = ROOT / "analytics" / "dbt" / "models" / "marts"
    kpi_sql = (mart_root / "mart_daily_kpis.sql").read_text(encoding="utf-8")
    category_sql = (mart_root / "mart_sales_by_category.sql").read_text(encoding="utf-8")
    city_sql = (mart_root / "mart_sales_by_city.sql").read_text(encoding="utf-8")
    trust_schema = (ROOT / "sql" / "002_trust_incident_schema.sql").read_text(encoding="utf-8")
    measures = (POWER_BI / "MetricGuard_Measures.dax").read_text(encoding="utf-8")

    kpi_columns = set(re.findall(r"\\bas\\s+([a-z][a-z0-9_]*)", kpi_sql, re.IGNORECASE))
    referenced_kpi_columns = set(re.findall(r"KPI\\[([a-z][a-z0-9_]*)\\]", measures))
    assert referenced_kpi_columns <= kpi_columns | {"batch_id"}

    for column in ("completed_orders", "gross_order_value"):
        assert re.search(rf"\\bas\\s+{column}\\b", category_sql, re.IGNORECASE)
        assert re.search(rf"\\bas\\s+{column}\\b", city_sql, re.IGNORECASE)

    for column in ("trust_score", "trust_state"):
        assert re.search(rf"\\b{column}\\b", trust_schema, re.IGNORECASE)
    for column in ("passed",):
        assert re.search(rf"\\b{column}\\b", trust_schema, re.IGNORECASE)
    for column in ("status", "batch_id"):
        assert re.search(rf"\\b{column}\\b", trust_schema, re.IGNORECASE)

    assert "successful_payment_amount" in kpi_sql
    assert "successful_refund_amount" in kpi_sql
    assert "successful_payment_amount, 0) - coalesce(r.successful_refund_amount, 0)" in kpi_sql
