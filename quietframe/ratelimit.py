from __future__ import annotations

from collections import defaultdict, deque
from time import monotonic


class SlidingWindowRateLimiter:
    """Small in-memory limiter for a single trusted development server."""

    def __init__(self, limit: int, window_seconds: float = 60) -> None:
        if limit < 1:
            raise ValueError("limit must be at least 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        self.limit = limit
        self.window_seconds = window_seconds
        self._requests: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str, now: float | None = None) -> bool:
        now = monotonic() if now is None else now
        requests = self._requests[key]
        while requests and now - requests[0] >= self.window_seconds:
            requests.popleft()
        if len(requests) >= self.limit:
            return False
        requests.append(now)
        if len(self._requests) > 1024:
            self._prune(now)
        return True

    def _prune(self, now: float) -> None:
        """Drop keys whose whole window has expired so memory stays bounded."""
        stale = [
            key for key, stamps in self._requests.items()
            if not stamps or now - stamps[-1] >= self.window_seconds
        ]
        for key in stale:
            del self._requests[key]
