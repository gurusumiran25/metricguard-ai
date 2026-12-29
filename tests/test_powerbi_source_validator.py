from decimal import Decimal

import pytest

from scripts import validate_powerbi_sources as validator


class FakeCursor:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class FakeConnection:
    def __init__(self, rows):
        self.rows = iter(rows)

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def execute(self, _query, _params=None):
        return FakeCursor(next(self.rows))


def install_fake_database(monkeypatch, rows):
    monkeypatch.setattr(validator, "database_url", lambda: "postgresql://test")
    monkeypatch.setattr(validator.psycopg, "connect", lambda _url: FakeConnection(rows))


def valid_rows():
    return [
        (1, Decimal("90.00"), Decimal("100.00"), Decimal("10.00"), 5, Decimal("120.00")),
        (0,),
        (5, Decimal("120.00")),
        (0,),
        (5, Decimal("120.00")),
        (3, 1, 3, 1),
        (1, 0, 0),
    ]


def test_source_validator_returns_reconciled_batch_evidence(monkeypatch):
    install_fake_database(monkeypatch, valid_rows())

    result = validator.validate_batch(7)

    assert result["status"] == "passed"
    assert result["batch_id"] == 7
    assert result["net_revenue"] == "90.00"
    assert result["sales"]["category"]["completed_orders"] == 5
    assert result["sales"]["city"]["duplicate_keys"] == 0
    assert result["quality"] == {"check_count": 3, "failed_count": 1}
    assert result["incidents"] == {"open": 1, "acknowledged": 0, "resolved": 0}


@pytest.mark.parametrize(
    ("row_index", "replacement", "message"),
    [
        (0, (1, Decimal("89.00"), Decimal("100.00"), Decimal("10.00"), 5, Decimal("120.00")), "Net revenue"),
        (1, (1,), "category mart contains"),
        (5, (3, 1, 2, 1), "Quality evaluation counts"),
    ],
)
def test_source_validator_fails_closed_on_reconciliation_errors(
    monkeypatch, row_index, replacement, message
):
    rows = valid_rows()
    rows[row_index] = replacement
    install_fake_database(monkeypatch, rows)

    with pytest.raises(RuntimeError, match=message):
        validator.validate_batch(7)


def test_source_validator_rejects_missing_batch(monkeypatch):
    rows = valid_rows()
    rows[0] = (0, None, None, None, None, None)
    install_fake_database(monkeypatch, rows)

    with pytest.raises(RuntimeError, match="exactly one row"):
        validator.validate_batch(7)
