"""The moment helpers return local times, so these tests check instants and
formats rather than exact strings, and pass in any timezone."""

from datetime import UTC, datetime, timedelta

import pytest

from fuse.utils import moment


def _parse(value: str) -> datetime:
    dt = datetime.fromisoformat(value)
    assert dt.tzinfo is not None
    assert dt.microsecond == 0
    return dt


def test_iso8601_timestamp_is_now() -> None:
    dt = _parse(moment.iso8601_timestamp())

    assert abs(datetime.now(UTC) - dt) < timedelta(seconds=5)


@pytest.mark.parametrize("days", [0, 1, 30])
def test_iso8601_timestamp_days_ago(days: int) -> None:
    dt = _parse(moment.iso8601_timestamp_days_ago(days))

    expected = datetime.now(UTC) - timedelta(days=days)
    assert abs(expected - dt) < timedelta(seconds=5)


def test_iso8601_timestamp_from_epoch() -> None:
    dt = _parse(moment.iso8601_timestamp_from_epoch(1_700_000_000))

    assert dt.timestamp() == 1_700_000_000


def test_iso8601_timestamp_from_epoch_accepts_a_string() -> None:
    dt = _parse(moment.iso8601_timestamp_from_epoch("1700000000"))

    assert dt.timestamp() == 1_700_000_000


@pytest.mark.parametrize(
    ("date", "fmt", "expected"),
    [
        ("20260131", "%Y%m%d", "2026-01-31"),
        ("31/01/2026", "%d/%m/%Y", "2026-01-31"),
    ],
)
def test_iso8601_date(date: str, fmt: str, expected: str) -> None:
    assert moment.iso8601_date(date, fmt) == expected


@pytest.mark.parametrize(
    ("date", "expected"),
    [
        ("20260131", "2026-01-30"),
        ("20260301", "2026-02-28"),
        ("20240301", "2024-02-29"),
        ("20260101", "2025-12-31"),
    ],
)
def test_iso8601_date_days_ago_is_the_day_before(
    date: str, expected: str
) -> None:
    assert moment.iso8601_date_days_ago(date) == expected


def test_iso8601_date_rejects_a_mismatched_format() -> None:
    with pytest.raises(ValueError):
        moment.iso8601_date("2026-01-31")
