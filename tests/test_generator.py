from datetime import date
from metricguard.generator import generate_batch


def test_generation_is_deterministic():
    a = generate_batch(date(2026, 12, 22), "clean", seed=42)
    b = generate_batch(date(2026, 12, 22), "clean", seed=42)
    assert a["metadata"]["content_sha256"] == b["metadata"]["content_sha256"]
    assert a["orders"] == b["orders"]


def test_batch_identity_changes_hash():
    a = generate_batch(date(2026, 12, 22), "clean", seed=42)
    b = generate_batch(date(2026, 12, 22), "clean", seed=43)
    assert a["metadata"]["content_sha256"] != b["metadata"]["content_sha256"]


def test_web_journey_is_linked_to_order():
    batch = generate_batch(date(2026, 12, 22), "clean", seed=42)
    order_ids = {o["order_id"] for o in batch["orders"]}
    purchases = [e for e in batch["web_events"] if e["event_type"] == "purchase_completed"]
    assert purchases and all(e["order_id"] in order_ids for e in purchases)


def test_duplicate_orders_fault_is_injected():
    clean = generate_batch(date(2026, 12, 22), "duplicate_orders", seed=42)
    baseline = generate_batch(date(2026, 12, 22), "clean", seed=42)
    assert len(clean["orders"]) == len(baseline["orders"]) + 1


def test_negative_payment_fault_is_injected():
    assert float(generate_batch(date(2026, 12, 22), "negative_payment", seed=42)["payments"][0]["amount"]) < 0


def test_missing_payment_file_fault_is_injected():
    assert generate_batch(date(2026, 12, 22), "missing_payment_file", seed=42)["payments"] == []


def test_revenue_drop_preserves_orders_and_removes_successful_payments():
    clean = generate_batch(date(2026, 12, 22), "clean", seed=42)
    faulty = generate_batch(date(2026, 12, 22), "revenue_drop", seed=42)
    assert len(faulty["orders"]) == len(clean["orders"])
    assert len(faulty["payments"]) < len(clean["payments"])
    assert len(faulty["payments"]) <= len(clean["payments"]) // 3


def test_late_batch_fault_is_in_metadata():
    batch = generate_batch(date(2026, 12, 22), "late_batch", seed=42)
    assert batch["metadata"]["late_by_hours"] == 18

def test_changed_kpi_definition_fault_is_versioned():
    batch = generate_batch(date(2026, 12, 22), "changed_kpi_definition", seed=42)
    assert batch["metadata"]["kpi_definition_version"] == "unapproved-v2"

def test_inflated_join_fault_is_marked_in_metadata():
    batch = generate_batch(date(2026, 12, 22), "inflated_join", seed=42)
    assert batch["metadata"]["join_cardinality_fault"] is True
