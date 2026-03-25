"""Tests for hourly incremental hour selection."""

from datetime import datetime, timezone

from src.ingest.fetch_hourly import get_target_hour
from src.common.io import write_json


def test_get_target_hour_uses_state_plus_one_hour(tmp_path):
    """If state exists, next run should process the next hour."""
    state_file = tmp_path / "state.json"
    write_json(
        str(state_file),
        {"last_processed_hour_utc": "2026-03-23T10:00:00+00:00"},
    )

    target = get_target_hour(str(state_file), lookback_hours=1)
    assert target == datetime(2026, 3, 23, 11, 0, tzinfo=timezone.utc)


def test_get_target_hour_without_state_returns_datetime(tmp_path):
    """If state does not exist, function still returns a valid datetime."""
    state_file = tmp_path / "missing_state.json"
    target = get_target_hour(str(state_file), lookback_hours=1)
    assert isinstance(target, datetime)
