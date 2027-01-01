"""Public liveness and server clock; no stored personal data is exposed."""
import sqlite3
from typing import Annotated

from fastapi import APIRouter, Depends

from .. import __version__
from ..db import get_conn
from ..pauses import paused_now
from ..settings import read_settings
from ..timeutil import now_ms

router = APIRouter()


@router.get("/health")
def health(conn: Annotated[sqlite3.Connection, Depends(get_conn)]) -> dict:
    settings = read_settings(conn)
    return {"status": "ok", "version": __version__, "contract": "quietframe.lifelog.v1",
            "mode": "live", "research_prototype": True, "certified_aid": False,
            "capture_paused": paused_now(conn), "local_first": settings["local_first"],
            "audio_enabled": settings["audio_enabled"]}


@router.get("/time")
def server_time() -> dict:
    return {"server_time_ms": now_ms()}
