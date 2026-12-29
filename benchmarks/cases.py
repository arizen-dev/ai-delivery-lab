"""Produce a JUnit report using pytest on 10,000 offset-aware timestamp checks."""

from datetime import UTC, datetime, timedelta, timezone

import pytest

from ai_delivery.inputs import instant

clock_ticks = pytest.mark.parametrize("tick", range(10_000))


@clock_ticks
def test_round_trip(tick):
    expected = datetime(2026, 1, 1, tzinfo=UTC) + timedelta(
        seconds=tick, microseconds=tick
    )
    offset = timezone(timedelta(minutes=((tick % 105) - 48) * 15))
    assert instant(expected.astimezone(offset).isoformat()) == expected
