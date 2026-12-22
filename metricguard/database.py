"""Transactional, idempotent PostgreSQL ingestion for generated batches."""
from __future__ import annotations
from collections import Counter
from datetime import date
import hashlib
import json
import os
from typing import Any

import psycopg
from psycopg.types.json import Jsonb

DOMAINS = {
    "products": "product_id",
    "customers": "customer_id",
    "orders": "order_id",
    "payments": "payment_id",
    "refunds": "refund_id",
    "web_events": "event_id",
}


class IngestionError(RuntimeError):
    """Raised when a batch cannot be safely loaded."""


def database_url() -> str:
    return os.environ.get(
        "METRICGUARD_DATABASE_URL",
        "postgresql://metricguard:metricguard_local_dev@localhost:5432/metricguard",
    )


def _validate_batch(batch: dict[str, Any]) -> tuple[date, str, int, str]:
    try:
        identity = batch["batch"]
        business_date = date.fromisoformat(identity["business_date"])
        scenario = str(identity["scenario"])
        seed = int(identity["seed"])
        digest = batch["metadata"]["content_sha256"]
    except (KeyError, TypeError, ValueError) as exc:
        raise IngestionError(f"Invalid batch manifest: {exc}") from exc
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
        raise IngestionError("content_sha256 must be a 64-character hexadecimal SHA-256")
    for domain, id_field in DOMAINS.items():
        rows = batch.get(domain)
        if not isinstance(rows, list):
            raise IngestionError(f"Batch domain '{domain}' must be a list (empty is allowed)")
        seen: set[str] = set()
        for row in rows:
            if not isinstance(row, dict) or not row.get(id_field):
                raise IngestionError(f"Every {domain} row must contain {id_field}")
            record_id = str(row[id_field])
            if record_id in seen:
                raise IngestionError(f"Duplicate {domain} identifier: {record_id}")
            seen.add(record_id)
    return business_date, scenario, seed, digest


def ingest_batch(batch: dict[str, Any], conninfo: str | None = None) -> dict[str, Any]:
    """Load one batch atomically. Same identity/hash is a no-op; changed hash replaces it."""
    business_date, scenario, seed, digest = _validate_batch(batch)
    counts = {domain: len(batch[domain]) for domain in DOMAINS}
    with psycopg.connect(conninfo or database_url()) as conn:
        with conn.transaction():
            existing = conn.execute(
                """SELECT batch_id, content_sha256 FROM ops.ingestion_batches
                   WHERE business_date=%s AND scenario=%s AND seed=%s FOR UPDATE""",
                (business_date, scenario, seed),
            ).fetchone()
            if existing and existing[1] == digest:
                return {"status": "skipped", "batch_id": existing[0], "row_counts": counts}
            if existing:
                batch_id = existing[0]
                conn.execute("DELETE FROM raw.source_records WHERE batch_id=%s", (batch_id,))
                conn.execute(
                    """UPDATE ops.ingestion_batches
                       SET content_sha256=%s, synthetic=%s, status='replaced',
                           row_counts=%s, metadata=%s, loaded_at=NOW()
                       WHERE batch_id=%s""",
                    (digest, bool(batch.get("metadata", {}).get("synthetic", True)),
                     Jsonb(counts), Jsonb(batch.get("metadata", {})), batch_id),
                )
                status = "replaced"
            else:
                row = conn.execute(
                    """INSERT INTO ops.ingestion_batches
                       (business_date,scenario,seed,content_sha256,synthetic,status,row_counts,metadata)
                       VALUES (%s,%s,%s,%s,%s,'loaded',%s,%s) RETURNING batch_id""",
                    (business_date, scenario, seed, digest,
                     bool(batch.get("metadata", {}).get("synthetic", True)), Jsonb(counts), Jsonb(batch.get("metadata", {}))),
                ).fetchone()
                batch_id, status = row[0], "loaded"

            for domain, id_field in DOMAINS.items():
                records = [
                    (batch_id, domain, str(row[id_field]), Jsonb(row))
                    for row in batch[domain]
                ]
                if records:
                    with conn.cursor() as cursor:
                        cursor.executemany(
                            """INSERT INTO raw.source_records(batch_id,domain,record_id,payload)
                               VALUES (%s,%s,%s,%s)""",
                            records,
                        )
    return {"status": status, "batch_id": batch_id, "row_counts": counts}


def load_json_file(path: str, conninfo: str | None = None) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as handle:
        batch = json.load(handle)
    return ingest_batch(batch, conninfo)


def verify_schema(conninfo: str | None = None) -> bool:
    with psycopg.connect(conninfo or database_url()) as conn:
        result = conn.execute(
            "SELECT to_regclass('raw.source_records'), to_regclass('ops.ingestion_batches')"
        ).fetchone()
    return bool(result and result[0] and result[1])
