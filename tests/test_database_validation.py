from datetime import date
import pytest
from metricguard.generator import generate_batch
from metricguard.database import IngestionError, _validate_batch


def test_manifest_and_domains_validate():
    batch = generate_batch(date(2026, 12, 22), "clean", seed=42)
    business_date, scenario, seed, digest = _validate_batch(batch)
    assert business_date == date(2026, 12, 22)
    assert scenario == "clean"
    assert seed == 42
    assert len(digest) == 64


def test_duplicate_source_ids_are_rejected_before_database_write():
    batch = generate_batch(date(2026, 12, 22), "duplicate_orders", seed=42)
    with pytest.raises(IngestionError, match="Duplicate orders identifier"):
        _validate_batch(batch)


def test_missing_domain_is_rejected():
    batch = generate_batch(date(2026, 12, 22), "clean", seed=42)
    del batch["payments"]
    with pytest.raises(IngestionError, match="payments"):
        _validate_batch(batch)
