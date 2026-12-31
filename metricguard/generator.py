"""Deterministic synthetic commerce batch generator."""
from __future__ import annotations
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from random import Random
from typing import Any
import hashlib
import json

from metricguard.contracts import BatchIdentity, Scenario

CITIES = ["Hyderabad", "Bengaluru", "Pune", "Chennai", "Delhi"]
CATEGORIES = ["Electronics", "Home", "Fashion", "Beauty"]
EVENTS = ["product_view", "add_to_cart", "checkout_started", "purchase_completed"]


def _id(prefix: str, number: int) -> str:
    return f"{prefix}-{number:05d}"


def generate_batch(business_date: date, scenario: Scenario | str = Scenario.CLEAN,
                   seed: int = 42, sessions: int = 120) -> dict[str, Any]:
    scenario = Scenario(scenario)
    identity = BatchIdentity(business_date=business_date.isoformat(), scenario=scenario, seed=seed)
    rng = Random(seed)
    products = [{"product_id": _id("P", i), "category": CATEGORIES[(i - 1) % 4],
                 "unit_price": str(Decimal(rng.randint(250, 18000)))}
                for i in range(1, 13)]
    customers = [{"customer_id": _id("C", i), "city": CITIES[(i - 1) % 5]}
                 for i in range(1, sessions + 1)]
    orders, payments, refunds, events = [], [], [], []
    base = datetime.combine(business_date, time(8), tzinfo=timezone.utc)
    for i in range(1, sessions + 1):
        customer, product = customers[i - 1], products[rng.randrange(len(products))]
        amount = Decimal(product["unit_price"]) * rng.randint(1, 2)
        order_id, session_id = _id("O", i), _id("S", i)
        order_time = base + timedelta(minutes=i * 3)
        converted = rng.random() < 0.62
        journey = EVENTS if converted else EVENTS[:rng.choice([1, 2, 3])]
        for j, event_type in enumerate(journey):
            events.append({"event_id": _id("E", len(events) + 1), "session_id": session_id,
                "customer_id": customer["customer_id"], "event_type": event_type,
                "event_ts": (order_time + timedelta(seconds=j * 40)).isoformat(),
                "order_id": order_id if event_type == "purchase_completed" else None})
        if converted:
            orders.append({"order_id": order_id, "customer_id": customer["customer_id"],
                "product_id": product["product_id"], "order_ts": order_time.isoformat(),
                "quantity": 1, "order_amount": str(amount), "status": "completed"})
            payments.append({"payment_id": _id("PAY", i), "order_id": order_id,
                "amount": str(amount), "status": "success"})
            if rng.random() < 0.08:
                refunds.append({"refund_id": _id("R", len(refunds) + 1), "order_id": order_id,
                    "amount": str((amount * Decimal("0.25")).quantize(Decimal("0.01"))),
                    "status": "success"})
    fault_meta = {}
    if scenario == Scenario.DUPLICATE_ORDERS and orders: orders.append(dict(orders[0]))
    elif scenario == Scenario.NULL_CUSTOMER_ID and orders: orders[0]["customer_id"] = None
    elif scenario == Scenario.NEGATIVE_PAYMENT and payments: payments[0]["amount"] = "-125.00"
    elif scenario == Scenario.REFUND_EXCEEDS_ORDER and orders:
        refunds.append({"refund_id":"R-FAULT","order_id":orders[0]["order_id"],
                        "amount":str(Decimal(orders[0]["order_amount"])*2),"status":"success"})
    elif scenario == Scenario.UNKNOWN_PRODUCT and orders: orders[0]["product_id"] = "P-UNKNOWN"
    elif scenario == Scenario.ROW_COUNT_DROP: orders = orders[:max(1, len(orders)//3)]
    elif scenario == Scenario.REVENUE_DROP:
        # Preserve the order population but remove most successful payments so
        # payment-to-order reconciliation detects revenue leakage independently
        # from the row-count-drop scenario.
        retained_order_ids = {order["order_id"] for order in orders[:max(1, len(orders)//3)]}
        payments = [payment for payment in payments if payment["order_id"] in retained_order_ids]
        refunds = [refund for refund in refunds if refund["order_id"] in retained_order_ids]
    elif scenario == Scenario.INVALID_TIMESTAMP and orders: orders[0]["order_ts"] = "not-a-timestamp"
    elif scenario == Scenario.UNEXPECTED_CATEGORY: products[0]["category"] = "Unclassified-Category"
    elif scenario == Scenario.SCHEMA_DRIFT and orders:
        orders[0]["order_amount_usd"] = orders[0].pop("order_amount")
    elif scenario == Scenario.RECONCILIATION_MISMATCH and payments:
        payments[0]["amount"] = str(Decimal(payments[0]["amount"])+Decimal("999.00"))
    elif scenario == Scenario.MISSING_PAYMENT_FILE: payments = []
    elif scenario == Scenario.LATE_BATCH: fault_meta = {"late_by_hours": 18}
    elif scenario == Scenario.CHANGED_KPI_DEFINITION: fault_meta = {"kpi_definition_version": "unapproved-v2"}
    elif scenario == Scenario.INFLATED_JOIN: fault_meta = {"join_cardinality_fault": True}
    batch = {"batch": identity.model_dump(mode="json"), "products": products, "customers": customers,
             "orders": orders, "payments": payments, "refunds": refunds, "web_events": events,
             "metadata": {"synthetic": True, "kpi_definition_version": "v1", **fault_meta}}
    canonical = json.dumps(batch, sort_keys=True, separators=(",", ":"))
    batch["metadata"]["content_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    return batch
