"""Regression tests for complete Power BI relationship declarations.

The project validator resolves endpoint fields; these tests additionally ensure
that every declared relationship has exactly one source and target endpoint.
"""
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELATIONSHIPS = (
    ROOT / "powerbi" / "MetricGuard_AI.SemanticModel"
    / "definition" / "relationships.tmdl"
)
TABLES = (
    ROOT / "powerbi" / "MetricGuard_AI.SemanticModel"
    / "definition" / "tables" / "MetricGuardTables.tmdl"
)
VALIDATOR_PATH = ROOT / "scripts" / "validate_powerbi_project.py"


def relationship_errors(source: str) -> list[str]:
    """Return structural errors for missing, repeated, or incomplete relations."""
    blocks = [
        block for block in re.split(r"(?m)(?=^relationship )", source.strip())
        if block.strip()
    ]
    errors: list[str] = []
    names: list[str] = []
    for block in blocks:
        lines = block.splitlines()
        header = re.fullmatch(r"relationship (.+)", lines[0].strip())
        if not header:
            errors.append(f"invalid relationship declaration: {lines[0]!r}")
            continue
        name = header.group(1)
        names.append(name)
        for key in ("fromColumn", "toColumn", "crossFilteringBehavior"):
            matches = re.findall(rf"(?m)^\t{key}: (.+)$", block)
            if len(matches) != 1:
                errors.append(
                    f"{name}: expected exactly one {key}, found {len(matches)}"
                )
        behaviors = re.findall(
            r"(?m)^\tcrossFilteringBehavior: (.+)$", block
        )
        if behaviors and behaviors[0] != "oneDirection":
            errors.append(f"{name}: unsupported cross-filter behavior {behaviors[0]!r}")
    duplicates = sorted({name for name in names if names.count(name) > 1})
    errors.extend(f"duplicate relationship name: {name}" for name in duplicates)
    return errors


def test_every_power_bi_relationship_has_both_endpoints_and_one_direction():
    source = RELATIONSHIPS.read_text(encoding="utf-8")
    assert relationship_errors(source) == []


def test_relationship_validator_rejects_missing_or_duplicate_endpoints():
    incomplete = (
        "relationship KPI_Orders\n"
        "\tfromColumn: KPI.batch_id\n"
        "\tcrossFilteringBehavior: oneDirection\n"
    )
    duplicated = (
        "relationship KPI_Orders\n"
        "\tfromColumn: KPI.batch_id\n"
        "\tfromColumn: KPI.batch_id\n"
        "\ttoColumn: Orders.batch_id\n"
        "\tcrossFilteringBehavior: oneDirection\n"
    )

    assert "KPI_Orders: expected exactly one toColumn, found 0" in relationship_errors(incomplete)
    assert "KPI_Orders: expected exactly one fromColumn, found 2" in relationship_errors(duplicated)


def test_all_relationship_endpoints_resolve_to_declared_model_columns():
    spec = importlib.util.spec_from_file_location(
        "validate_powerbi_project", VALIDATOR_PATH
    )
    validator = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(validator)

    fields = validator.parse_semantic_model_fields(
        TABLES.read_text(encoding="utf-8")
    )
    source = RELATIONSHIPS.read_text(encoding="utf-8")
    endpoints = re.findall(
        r"(?m)^\t(?:fromColumn|toColumn): (.+)$", source
    )
    assert len(endpoints) == 16
    assert all(
        validator.validate_relationship_endpoint(endpoint, fields) is None
        for endpoint in endpoints
    )
