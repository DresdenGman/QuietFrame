"""Unit tests for the per-device sliding window limiter."""

import pytest

from quietframe.ratelimit import SlidingWindowRateLimiter


def test_a_key_at_its_limit_is_refused():
    limiter = SlidingWindowRateLimiter(limit=2, window_seconds=60)
    assert limiter.allow("glasses", now=0) is True
    assert limiter.allow("glasses", now=1) is True
    assert limiter.allow("glasses", now=2) is False


def test_a_request_exactly_one_window_after_the_oldest_is_allowed():
    limiter = SlidingWindowRateLimiter(limit=1, window_seconds=60)
    assert limiter.allow("glasses", now=0) is True
    # A refused request is not recorded, so it cannot push the window along:
    # the next request still frees up at 60, not at 60 + the refusal.
    assert limiter.allow("glasses", now=59.999) is False
    assert limiter.allow("glasses", now=60) is True


def test_a_saturated_key_does_not_block_another_key():
    limiter = SlidingWindowRateLimiter(limit=1, window_seconds=60)
    assert limiter.allow("glasses-a", now=0) is True
    assert limiter.allow("glasses-a", now=1) is False
    assert limiter.allow("glasses-b", now=1) is True


@pytest.mark.parametrize("limit", [0, -1])
def test_a_limit_below_one_is_rejected(limit):
    with pytest.raises(ValueError, match="limit must be at least 1"):
        SlidingWindowRateLimiter(limit=limit)


@pytest.mark.parametrize("window_seconds", [0, -0.5])
def test_a_non_positive_window_is_rejected(window_seconds):
    with pytest.raises(ValueError, match="window_seconds must be positive"):
        SlidingWindowRateLimiter(limit=1, window_seconds=window_seconds)


def test_keys_idle_for_a_whole_window_are_pruned_past_the_threshold():
    limiter = SlidingWindowRateLimiter(limit=1, window_seconds=60)
    for index in range(1024):
        assert limiter.allow(f"unit-{index}", now=0) is True
    assert len(limiter._requests) == 1024

    # The next new key crosses the internal threshold. Every earlier key has
    # been idle for a full window by now, so only the fresh key survives.
    assert limiter.allow("fresh", now=60) is True
    assert list(limiter._requests) == ["fresh"]
