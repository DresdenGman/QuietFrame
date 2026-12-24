from dataclasses import asdict

import pytest

from quietframe.guidance import Guidance, Observation
from quietframe.telemetry import EventLog


def record(log: EventLog, message: str):
    return log.record(Observation("obstacle", 0.9), Guidance("info", message, False))


@pytest.mark.parametrize("capacity", [0, -1])
def test_invalid_capacity_names_the_parameter(capacity):
    with pytest.raises(ValueError, match="max_events"):
        EventLog(max_events=capacity)


def test_capacity_one_evicts_the_oldest_event():
    log = EventLog(max_events=1)
    record(log, "first")
    latest = record(log, "second")
    assert len(log) == 1
    assert log.recent() == [asdict(latest)]


def test_recent_returns_newest_first_and_respects_limit():
    log = EventLog()
    first, second, third = [record(log, name) for name in ("first", "second", "third")]
    assert log.recent(2) == [asdict(third), asdict(second)]
    assert log.recent() == [asdict(third), asdict(second), asdict(first)]


@pytest.mark.parametrize("limit", [0, -1])
def test_nonpositive_limit_returns_no_events(limit):
    log = EventLog()
    record(log, "first")
    assert log.recent(limit) == []


def test_clear_empties_log():
    log = EventLog()
    record(log, "first")
    log.clear()
    assert len(log) == 0
    assert log.recent() == []
