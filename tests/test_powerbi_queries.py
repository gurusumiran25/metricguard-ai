from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_power_bi_power_query_pack_covers_all_report_sources_without_credentials():
    source = (ROOT / "powerbi" / "MetricGuard_Queries.m").read_text(encoding="utf-8")

    expected = (
        ("KPI", "analytics_gold", "mart_daily_kpis"),
        ("Category_Sales", "analytics_gold", "mart_sales_by_category"),
        ("City_Sales", "analytics_gold", "mart_sales_by_city"),
        ("Orders", "analytics_gold", "fct_orders"),
        ("Payments", "analytics_gold", "fct_payments"),
        ("Refunds", "analytics_gold", "fct_refunds"),
        ("Evaluations", "quality", "evaluation_runs"),
        ("Checks", "quality", "check_results"),
        ("Incidents", "incidents", "incident_records"),
    )

    for query_name, schema, table in expected:
        assert f"shared {query_name} =" in source
        assert f'Schema="{schema}", Item="{table}"' in source

    assert source.count("PostgreSQL.Database(") == len(expected)
    assert "password" not in source.lower()
    assert "api_key" not in source.lower()


def test_power_query_section_is_not_misrepresented_as_a_single_blank_query_script():
    source = (ROOT / "powerbi" / "MetricGuard_Queries.m").read_text(encoding="utf-8")

    assert "Source reference only" in source
    assert "each shared query below as a separate blank query" in source
    assert "Paste this complete script into a blank query" not in source
