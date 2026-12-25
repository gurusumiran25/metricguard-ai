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
