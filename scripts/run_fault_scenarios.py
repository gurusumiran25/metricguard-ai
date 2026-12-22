"""CI integration exercise for the deterministic fault catalogue."""
from datetime import date
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from metricguard.database import IngestionError, ingest_batch
from metricguard.generator import generate_batch
from metricguard.trust import evaluate_batch

DAY = date(2026, 12, 22)
SEED = 42
EXPECTED = {
    "negative_payment": "negative_payment",
    "refund_exceeds_order": "refund_exceeds_order",
    "unknown_product": "unknown_product",
    "late_batch": "late_batch",
    "missing_payment_file": "missing_payments",
    "row_count_drop": "row_count_drop",
    "revenue_drop": "row_count_drop",
    "invalid_timestamp": "invalid_order_timestamp",
    "unexpected_category": "unexpected_category",
    "schema_drift": "schema_drift",
    "reconciliation_mismatch": "payment_order_reconciliation",
    "changed_kpi_definition": "changed_kpi_definition",
    "inflated_join": "inflated_join",
    "null_customer_id": "unknown_customer",
}

def main() -> None:
    clean = ingest_batch(generate_batch(DAY, "clean", SEED, 120))
    batch_ids = {}
    for scenario in EXPECTED:
        result = ingest_batch(generate_batch(DAY, scenario, SEED, 120))
        batch_ids[scenario] = result["batch_id"]

    try:
        ingest_batch(generate_batch(DAY, "duplicate_orders", SEED, 120))
    except IngestionError:
        print("PASS duplicate_orders: rejected before database write")
    else:
        raise AssertionError("duplicate_orders fault was not rejected")

    project = str(Path(__file__).resolve().parents[1] / "analytics" / "dbt")
    subprocess.run(["dbt", "build", "--project-dir", project, "--profiles-dir", project], check=True)

    clean_result = evaluate_batch(clean["batch_id"])
    assert clean_result["trust_state"] == "Healthy", clean_result
    print(f"PASS clean: trust={clean_result['trust_state']} score={clean_result['trust_score']}")

    for scenario, expected_key in EXPECTED.items():
        result = evaluate_batch(batch_ids[scenario])
        failed_keys = {check["check_key"] for check in result["checks"] if not check["passed"]}
        if expected_key not in failed_keys:
            raise AssertionError(f"{scenario}: expected {expected_key}; failed checks={sorted(failed_keys)}")
        print(f"PASS {scenario}: detected {expected_key}; trust={result['trust_state']}")

if __name__ == "__main__":
    main()
