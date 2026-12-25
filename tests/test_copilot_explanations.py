"""Regression tests for plain-language, evidence-grounded copilot explanations."""
from metricguard.api import _display_number, _plain_language_fallback


def test_copilot_fallback_explains_metrics_and_quality_risks_in_plain_language():
    batch = {
        "batch_id": 4,
        "business_date": "2026-12-25",
        "scenario": "clean",
        "trust_state": "At Risk",
        "trust_score": 92,
        "loaded_at": "2026-12-25T08:10:00+05:30",
    }
    kpis = {
        "net_revenue": 549676.75,
        "orders_placed": 20,
        "completed_orders": 18,
        "payment_failure_rate": 0.10,
        "session_conversion_rate": 0.12,
        "average_order_value": 30537.60,
        "successful_refund_amount": 1200,
    }
    checks = [{
        "check_key": "payment_order_reconciliation",
        "severity": "warning",
        "passed": False,
        "message": "Successful payments do not reconcile to completed order amounts.",
        "observed_value": {"difference": 1250, "affected_orders": 2},
    }]

    answer = _plain_language_fallback(batch, kpis, checks, "Why is trust at risk?")

    assert "### 1. Overall status" in answer
    assert "### 2. Business performance" in answer
    assert "### 3. Data-quality risks" in answer
    assert "### 4. Recommended actions" in answer
    assert "### 5. Evidence and scope" in answer
    assert "₹5,49,676.75" in answer
    assert "10.0%" in answer
    assert "18 of 20 orders were completed" in answer
    assert "Payment order reconciliation" in answer
    assert "difference: 1250" in answer
    assert "review the next batch" not in answer
    assert "batch #4 only" in answer


def test_copilot_fallback_does_not_invent_kpis_when_mart_is_missing():
    batch = {
        "batch_id": 9,
        "business_date": "2026-12-25",
        "scenario": "clean",
        "trust_state": None,
        "trust_score": None,
    }

    answer = _plain_language_fallback(batch, None, [], "Summarize this batch.")

    assert "Not evaluated" in answer
    assert "KPI mart is not available" in answer
    assert "revenue and conversion cannot be assessed" in answer
    assert "No failed quality checks were returned" in answer


def test_display_number_handles_missing_and_indian_currency_grouping():
    assert _display_number(None) == "Not available"
    assert _display_number(549676.75, "money") == "₹5,49,676.75"
    assert _display_number(0.125, "percent") == "12.5%"
    assert _display_number(92, "score") == "92/100"
