"""Validate Power BI source marts against their batch-level contracts.

Run from the repository root after dbt build and quality evaluation:
    python scripts/validate_powerbi_sources.py --batch-id 1

The script is read-only and never changes source data.
"""
from __future__ import annotations

import argparse
import json
from decimal import Decimal
from typing import Any

import psycopg

from metricguard.database import database_url


def _one(conn: psycopg.Connection[Any], query: str, batch_id: int) -> tuple[Any, ...]:
    row = conn.execute(query, (batch_id,)).fetchone()
    if row is None:
        raise RuntimeError(f"No source row found for batch_id={batch_id}")
    return row


def validate_batch(batch_id: int) -> dict[str, Any]:
    """Run source-grain, KPI, sales, and quality reconciliation checks."""
    with psycopg.connect(database_url()) as conn:
        kpi = _one(
            conn,
            """
            SELECT COUNT(*), MAX(net_revenue), MAX(successful_payment_amount),
                   MAX(successful_refund_amount), MAX(completed_orders),
                   MAX(gross_order_value)
            FROM analytics_gold.mart_daily_kpis
            WHERE batch_id = %s
            """,
            batch_id,
        )
        row_count, net_revenue, paid, refunded, completed, gross = kpi
        if row_count != 1:
            raise RuntimeError(f"KPI mart must contain exactly one row; found {row_count}")
        expected_net = (paid or Decimal("0")) - (refunded or Decimal("0"))
        if abs((net_revenue or Decimal("0")) - expected_net) > Decimal("0.01"):
            raise RuntimeError("Net revenue does not reconcile to successful payments less refunds")

        sales_totals: dict[str, dict[str, Any]] = {}
        for label, table, dimension in (
            ("category", "analytics_gold.mart_sales_by_category", "category"),
            ("city", "analytics_gold.mart_sales_by_city", "city"),
        ):
            duplicates = conn.execute(
                f"""
                SELECT COUNT(*) FROM (
                    SELECT batch_id, {dimension}
                    FROM {table}
                    WHERE batch_id = %s
                    GROUP BY batch_id, {dimension}
                    HAVING COUNT(*) > 1
                ) AS duplicate_keys
                """,
                (batch_id,),
            ).fetchone()[0]
            totals = _one(
                conn,
                f"""
                SELECT COALESCE(SUM(completed_orders), 0),
                       COALESCE(SUM(gross_order_value), 0)
                FROM {table} WHERE batch_id = %s
                """,
                batch_id,
            )
            if duplicates:
                raise RuntimeError(f"{label} mart contains {duplicates} duplicate dimension keys")
            if totals[0] != completed or abs(totals[1] - gross) > Decimal("0.01"):
                raise RuntimeError(f"{label} totals do not reconcile to the KPI mart")
            sales_totals[label] = {
                "completed_orders": totals[0],
                "gross_order_value": str(totals[1]),
                "duplicate_keys": duplicates,
            }

        evaluation = conn.execute(
            """
            SELECT e.check_count, e.failed_count,
                   COUNT(c.check_id),
                   COUNT(c.check_id) FILTER (WHERE NOT c.passed)
            FROM quality.evaluation_runs AS e
            LEFT JOIN quality.check_results AS c USING (evaluation_id)
            WHERE e.batch_id = %s
            GROUP BY e.evaluation_id, e.check_count, e.failed_count, e.evaluated_at
            ORDER BY e.evaluated_at DESC
            LIMIT 1
            """,
            (batch_id,),
        ).fetchone()
        if evaluation is None:
            raise RuntimeError(f"No quality evaluation found for batch_id={batch_id}")
        if evaluation[0] != evaluation[2] or evaluation[1] != evaluation[3]:
            raise RuntimeError("Quality evaluation counts do not reconcile to imported check rows")

        incidents = conn.execute(
            """
            SELECT COUNT(*) FILTER (WHERE status = 'open'),
                   COUNT(*) FILTER (WHERE status = 'acknowledged'),
                   COUNT(*) FILTER (WHERE status = 'resolved')
            FROM incidents.incident_records
            WHERE batch_id = %s
            """,
            (batch_id,),
        ).fetchone()

    return {
        "batch_id": batch_id,
        "status": "passed",
        "kpi_rows": row_count,
        "net_revenue": str(net_revenue),
        "sales": sales_totals,
        "quality": {
            "check_count": evaluation[0],
            "failed_count": evaluation[1],
        },
        "incidents": {
            "open": incidents[0],
            "acknowledged": incidents[1],
            "resolved": incidents[2],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-id", type=int, required=True)
    args = parser.parse_args()
    if args.batch_id <= 0:
        parser.error("--batch-id must be a positive integer")
    try:
        result = validate_batch(args.batch_id)
    except Exception as exc:
        print(json.dumps({"batch_id": args.batch_id, "status": "failed", "error": str(exc)}))
        return 1
    print(json.dumps(result, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
