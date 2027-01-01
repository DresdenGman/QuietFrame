"""Bearer-only owner and device dependencies; no token plaintext is persisted."""
import hashlib
import hmac
import sqlite3
from typing import Annotated

from fastapi import Depends, Header, Request

from .db import get_conn
from .errors import APIError

DeviceRow = sqlite3.Row


def sha256_hex(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _bearer(authorization: str | None, prefix: str, invalid: APIError) -> str:
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token.startswith(prefix) or any(c.isspace() for c in token):
        raise invalid
    return token


def require_owner(request: Request, authorization: Annotated[str | None, Header()] = None) -> None:
    invalid = APIError(401, "not_authenticated", "Owner authentication required")
    token = _bearer(authorization, "llo_", invalid)
    expected = request.app.state.owner_token_sha256
    if not expected or not hmac.compare_digest(sha256_hex(token), expected):
        raise invalid


def require_device(conn: Annotated[sqlite3.Connection, Depends(get_conn)],
                   authorization: Annotated[str | None, Header()] = None,
                   x_device_id: Annotated[str | None, Header()] = None) -> DeviceRow:
    invalid = APIError(401, "invalid_token", "Invalid device token")
    token = _bearer(authorization, "lld_", invalid)
    row = conn.execute("SELECT * FROM devices WHERE token_prefix=?", (token[:12],)).fetchone()
    if (row is None or not hmac.compare_digest(sha256_hex(token), row["token_hash"])
            or row["id"] != x_device_id or row["revoked_ms"] is not None):
        raise invalid
    if not row["enabled"]:
        raise APIError(403, "device_disabled", "Device is disabled")
    return row
