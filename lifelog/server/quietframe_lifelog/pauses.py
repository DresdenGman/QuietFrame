"""Read-only half-open pause intervals; overlapping and adjacent pauses form a union."""
import sqlite3

from .timeutil import now_ms


def instant_paused(conn: sqlite3.Connection, ts_ms: int) -> bool:
    return conn.execute(
        "SELECT 1 FROM pause_intervals WHERE start_ms <= ? AND (end_ms IS NULL OR end_ms > ?) LIMIT 1",
        (ts_ms, ts_ms),
    ).fetchone() is not None


def paused_now(conn: sqlite3.Connection, ts_ms: int | None = None) -> bool:
    return instant_paused(conn, now_ms() if ts_ms is None else ts_ms)


def window_fully_paused(conn: sqlite3.Connection, start_ms: int, end_ms: int) -> bool:
    if end_ms <= start_ms:
        raise ValueError("window end must follow start")
    cursor = start_ms
    for row in conn.execute(
        "SELECT start_ms, end_ms FROM pause_intervals WHERE start_ms < ? "
        "AND (end_ms IS NULL OR end_ms > ?) ORDER BY start_ms",
        (end_ms, start_ms),
    ):
        if row["start_ms"] > cursor:
            return False
        stop = row["end_ms"]
        if stop is None or stop >= end_ms:
            return True
        cursor = max(cursor, stop)
    return False
