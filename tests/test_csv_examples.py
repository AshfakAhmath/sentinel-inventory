"""Check SNT-010 fixtures against SNT-004 without implementing an importer."""

import csv
from dataclasses import fields
from datetime import UTC, datetime
from pathlib import Path

import pytest

from sentinel.schemas import ContractError, Event, StockSnapshot, VerifiedFinding

EXAMPLES = Path(__file__).resolve().parents[1] / "data" / "examples" / "imports"


def _read(name):
    with (EXAMPLES / name).open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        header = reader.fieldnames
        rows = list(reader)
    assert header is not None and len(header) == len(set(header))
    assert all(None not in row and None not in row.values() for row in rows)
    return header, rows


def _as_record(record_type, row):
    values = dict(row)
    for field in ("effective_at", "available_at", "verified_at"):
        if field in values:
            values[field] = datetime.fromisoformat(values[field])
    for field in ("device_id", "transaction_id"):
        if field in values:
            values[field] = values[field] or None
    for field in ("quantity", "recorded_quantity"):
        if field in values:
            values[field] = float(values[field]) if values[field] else None
    if "synthetic" in values:
        values["synthetic"] = {"true": True, "false": False}[values["synthetic"]]
    return record_type(**values)


@pytest.mark.parametrize(
    ("template", "sample", "record_type", "record_id"),
    [
        ("stock_snapshot_template.csv", "synthetic_stock_snapshots_valid.csv", StockSnapshot, "snapshot_id"),
        ("movement_event_template.csv", "synthetic_movement_events_valid.csv", Event, "event_id"),
        ("verified_count_template.csv", "synthetic_verified_counts_valid.csv", VerifiedFinding, "outcome_id"),
    ],
)
def test_template_and_sample_match_shared_records(template, sample, record_type, record_id):
    header, empty = _read(template)
    sample_header, rows = _read(sample)
    assert not empty
    assert sample_header == header
    assert set(header) == {field.name for field in fields(record_type)}
    assert sample.startswith("synthetic_")
    records = [_as_record(record_type, row) for row in rows]
    assert records
    assert len({getattr(record, record_id) for record in records}) == len(records)
    assert all(record.source.startswith("synthetic-") for record in records)
    assert all(getattr(record, record_id).startswith(("synthetic-", "SYN-")) for record in records)
    if record_type is not VerifiedFinding:
        assert all(record.synthetic is True for record in records)


def test_valid_observations_preserve_timezone_negative_stock_and_unknown_quantity():
    _, snapshot_rows = _read("synthetic_stock_snapshots_valid.csv")
    local_snapshot, utc_snapshot, _ = [_as_record(StockSnapshot, row) for row in snapshot_rows]
    assert local_snapshot.effective_at.astimezone(UTC) == utc_snapshot.effective_at
    assert utc_snapshot.recorded_quantity == -2
    assert utc_snapshot.device_id is None

    _, event_rows = _read("synthetic_movement_events_valid.csv")
    _, shipment, missed_read = [_as_record(Event, row) for row in event_rows]
    assert missed_read.quantity is None
    assert missed_read.event_id != shipment.event_id
    assert missed_read.transaction_id == shipment.transaction_id


def test_missing_stock_key_is_rejected_by_shared_record():
    _, rows = _read("synthetic_stock_snapshot_invalid_missing_key.csv")
    with pytest.raises(ContractError) as error:
        _as_record(StockSnapshot, rows[0])
    assert error.value.field == "lot"


def test_wrong_unit_disagrees_with_reference_sku_without_assuming_a_conversion():
    _, rows = _read("synthetic_stock_snapshot_invalid_wrong_unit.csv")
    _, valid_rows = _read("synthetic_stock_snapshots_valid.csv")
    candidate = _as_record(StockSnapshot, rows[0])
    reference = next(row for row in valid_rows if row["sku"] == candidate.sku)
    # SNT-004 validates required unit text. The mismatch needs source context.
    assert reference["unit"] == "each"
    assert candidate.unit == "kg"


def test_duplicate_id_example_contains_an_exact_repeat_and_a_conflict():
    _, rows = _read("synthetic_movement_events_invalid_duplicate_id.csv")
    original, repeated, conflicting = [_as_record(Event, row) for row in rows]
    assert original == repeated
    assert conflicting.event_id == original.event_id
    assert conflicting.quantity != original.quantity
    assert {key for key in rows[0] if rows[0][key] != rows[2][key]} == {"quantity"}
