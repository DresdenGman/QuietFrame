import hashlib
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated

import pytest
import yaml
from fastapi import Depends
from fastapi.testclient import TestClient
from jsonschema import Draft202012Validator
from quietframe_lifelog import __version__
from quietframe_lifelog.app import create_app
from quietframe_lifelog.auth import require_device, require_owner, sha256_hex
from quietframe_lifelog.db import VEC_AVAILABLE, connect
from quietframe_lifelog.pauses import instant_paused, paused_now, window_fully_paused
from quietframe_lifelog.settings import defaults, get_setting, read_settings
from quietframe_lifelog.timeutil import local_day, now_ms

LIFELOG = Path(__file__).resolve().parents[3]
CONTRACTS = LIFELOG / "contracts"
OWNER = "llo_synthetic_owner_token_only_for_tests"
DEVICE = "lld_synthetic_device_token_only_for_tests"
DEVICE_ID = "dev_00000000000000000000000001"


@pytest.fixture
def database(tmp_path):
    return tmp_path / "isolated.sqlite"


@pytest.fixture
def app(database):
    return create_app(db_path=database, owner_token_sha256=sha256_hex(OWNER))


def test_schema_package_copy_and_pragmas(database):
    from quietframe_lifelog import db
    assert Path(db.__file__).with_name("schema.sql").read_bytes() == (CONTRACTS / "schema.sql").read_bytes()
    with closing(connect(database)) as conn:
        assert conn.row_factory is sqlite3.Row
        for pragma, expected in (("journal_mode", "wal"), ("foreign_keys", 1),
                                 ("busy_timeout", 5000), ("synchronous", 1)):
            assert conn.execute(f"PRAGMA {pragma}").fetchone()[0] == expected
        count = conn.execute("SELECT count(*) FROM sqlite_master").fetchone()[0]
        assert conn.execute("SELECT value FROM meta WHERE key='schema_version'").fetchone()[0] == "1"
    with closing(connect(database)) as conn:
        assert conn.execute("SELECT count(*) FROM sqlite_master").fetchone()[0] == count
    assert VEC_AVAILABLE is False


def test_defaults_and_stored_values(database, monkeypatch):
    monkeypatch.setenv("LIFELOG_TIMEZONE", "Asia/Karachi")
    with closing(connect(database)) as conn:
        assert get_setting(conn, "timezone") == "Asia/Karachi"
        assert read_settings(conn) == defaults()
        assert get_setting(conn, "audio_enabled") is False
        conn.execute("INSERT INTO settings VALUES (?,?,?)", ("timezone", '"UTC"', 1))
        conn.execute("INSERT INTO settings VALUES (?,?,?)", ("audio_enabled", "true", 1))
        assert get_setting(conn, "timezone") == "UTC"
        assert read_settings(conn)["audio_enabled"] is True
        assert read_settings(conn)["local_first"] is True
        assert get_setting(conn, "backup")["include_raw_audio"] is False


def test_local_day_across_timezone_and_dst():
    ms = int(datetime(2026, 11, 1, 6, 30, tzinfo=timezone.utc).timestamp() * 1000)
    assert local_day(ms, "America/Los_Angeles") == "2026-10-31"
    assert local_day(ms, "Asia/Karachi") == "2026-11-01"


def test_pause_union_and_boundaries(database):
    with closing(connect(database)) as conn:
        conn.executemany("INSERT INTO pause_intervals(id,start_ms,end_ms,source) VALUES(?,?,?,?)",
                         [("a", 10, 20, "owner"), ("b", 15, 30, "owner"), ("c", 30, 40, "owner"),
                          ("d", 50, None, "owner")])
        assert not instant_paused(conn, 9)
        assert instant_paused(conn, 10)
        assert instant_paused(conn, 20)
        assert not instant_paused(conn, 40)
        assert paused_now(conn, 60)
        assert not paused_now(conn, 45)
        assert window_fully_paused(conn, 10, 40)
        assert window_fully_paused(conn, 50, 5000)
        assert not window_fully_paused(conn, 10, 41)
        assert not window_fully_paused(conn, 40, 60)
        with pytest.raises(ValueError):
            window_fully_paused(conn, 1, 1)


def _validate_response(path, data):
    spec = yaml.safe_load((CONTRACTS / "openapi.yaml").read_text())
    schema = spec["paths"][path]["get"]["responses"]["200"]["content"]["application/json"]["schema"]
    if "$ref" in schema:
        schema = spec["components"]["schemas"][schema["$ref"].split("/")[-1]]
    Draft202012Validator(schema).validate(data)


def test_public_health_and_time(app, database):
    with TestClient(app) as client:
        response = client.get("/api/lifelog/health")
        assert response.status_code == 200
        expected = {"status": "ok", "version": __version__, "contract": "quietframe.lifelog.v1",
                    "mode": "live", "research_prototype": True, "certified_aid": False,
                    "capture_paused": False, "local_first": True, "audio_enabled": False}
        assert response.json() == expected
        _validate_response("/health", response.json())
        before = now_ms()
        clock = client.get("/api/lifelog/time")
        assert clock.status_code == 200
        _validate_response("/time", clock.json())
        assert before <= clock.json()["server_time_ms"] <= now_ms()
        with closing(connect(database)) as conn:
            conn.execute("INSERT INTO pause_intervals(id,start_ms,source) VALUES('p',0,'owner')")
            conn.commit()
        expected["capture_paused"] = True
        assert client.get("/api/lifelog/health").json() == expected


def test_auth_and_error_shape(app, database):
    @app.get("/test/owner", dependencies=[Depends(require_owner)])
    def owner():
        return {"ok": True}

    @app.get("/test/device")
    def device(row: Annotated[sqlite3.Row, Depends(require_device)]):
        return {"id": row["id"]}

    @app.post("/test/validation")
    def validation(body: dict):
        return body

    @app.get("/test/error")
    def failure():
        raise RuntimeError("private error not exposed")

    with closing(connect(database)) as conn:
        conn.execute("INSERT INTO devices(id,name,kind,token_prefix,token_hash,created_ms) VALUES(?,?,?,?,?,?)",
                     (DEVICE_ID, "synthetic", "phone_web", DEVICE[:12], sha256_hex(DEVICE), 0))
        conn.commit()
    device_headers = {"Authorization": "Bearer " + DEVICE, "X-Device-Id": DEVICE_ID}
    with TestClient(app, raise_server_exceptions=False) as client:
        assert client.get("/test/owner", headers={"Authorization": "Bearer "+OWNER}).json() == {"ok": True}
        for headers in ({}, {"Authorization": "Bearer llo_wrong"}, {"Authorization": "Basic "+OWNER}):
            response = client.get("/test/owner", headers=headers)
            assert response.status_code == 401 and response.json()["error"]["code"] == "not_authenticated"
        assert client.get("/test/device", headers=device_headers).json() == {"id": DEVICE_ID}
        for headers in ({}, {**device_headers, "Authorization": "Bearer "+DEVICE+"wrong"},
                        {**device_headers, "X-Device-Id": "wrong"}):
            response = client.get("/test/device", headers=headers)
            assert response.status_code == 401 and response.json() == {"error": {"code": "invalid_token", "message": "Invalid device token"}}
        with closing(connect(database)) as conn:
            conn.execute("UPDATE devices SET enabled=0")
            conn.commit()
        disabled = client.get("/test/device", headers=device_headers)
        assert disabled.status_code == 403 and disabled.json()["error"]["code"] == "device_disabled"
        with closing(connect(database)) as conn:
            conn.execute("UPDATE devices SET revoked_ms=1")
            conn.commit()
        revoked = client.get("/test/device", headers=device_headers)
        assert revoked.status_code == 401 and revoked.json()["error"]["code"] == "invalid_token"
        for response, status, code in (
            (client.get("/no-route"), 404, "not_found"),
            (client.post("/test/validation", json=[]), 422, "invalid_body"),
            (client.post("/test/validation", content="{", headers={"Content-Type": "application/json"}), 400, "bad_request"),
            (client.get("/test/error"), 500, "internal_error"),
        ):
            assert response.status_code == status
            assert set(response.json()) == {"error"}
            assert response.json()["error"]["code"] == code
            assert set(response.json()["error"]) == {"code", "message"}
            assert "private error" not in response.text


def test_cli_refuses_missing_owner_and_prints_valid_new_token(tmp_path):
    env = os.environ.copy()
    env.pop("LIFELOG_OWNER_TOKEN_SHA256", None)
    env["LIFELOG_DATA_DIR"] = str(tmp_path / "never-created")
    def command(*args):
        return subprocess.run([sys.executable, "-m", "quietframe_lifelog", *args],
                              cwd=tmp_path, env=env, capture_output=True, text=True, timeout=10)
    refused = command("serve")
    assert refused.returncode != 0 and "LIFELOG_OWNER_TOKEN_SHA256 is required" in refused.stderr
    assert not (tmp_path / "never-created").exists()
    generated = command("owner-token")
    assert generated.returncode == 0
    token, entry = generated.stdout.splitlines()
    assert token.startswith("llo_") and entry == "LIFELOG_OWNER_TOKEN_SHA256=" + hashlib.sha256(token.encode()).hexdigest()


def test_dev_never_exposes_ephemeral_owner_token_on_non_loopback(tmp_path):
    env = os.environ.copy()
    env.pop("LIFELOG_OWNER_TOKEN_SHA256", None)
    env["LIFELOG_HOST"] = "0.0.0.0"
    result = subprocess.run([sys.executable, "-m", "quietframe_lifelog", "serve", "--dev"],
                            cwd=tmp_path, env=env, capture_output=True, text=True, timeout=10)
    assert result.returncode != 0
    assert "loopback" in result.stderr and "llo_" not in result.stdout
