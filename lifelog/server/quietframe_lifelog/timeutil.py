"""UTC millisecond clock and owner-local day conversion."""
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def now_ms() -> int:
    return time.time_ns() // 1_000_000


def local_day(ts_ms: int, tz: str) -> str:
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).astimezone(ZoneInfo(tz)).date().isoformat()
