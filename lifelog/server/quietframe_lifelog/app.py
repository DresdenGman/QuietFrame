"""Create a local FastAPI app and compose available routers."""
import importlib
import logging
import os
import re
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from . import __version__
from .api.core import router

log = logging.getLogger(__name__)


def create_app(*, db_path: str | Path | None = None, owner_token_sha256: str | None = None) -> FastAPI:
    app = FastAPI(title="QuietFrame Lifelog", version=__version__)
    app.state.db_path = db_path
    owner_hash = owner_token_sha256 if owner_token_sha256 is not None else os.getenv("LIFELOG_OWNER_TOKEN_SHA256")
    if owner_hash is not None and not re.fullmatch(r"[a-fA-F0-9]{64}", owner_hash):
        raise ValueError("LIFELOG_OWNER_TOKEN_SHA256 must be a 64-character hex digest")
    app.state.owner_token_sha256 = owner_hash.lower() if owner_hash else None

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException) -> JSONResponse:
        detail = exc.detail
        if isinstance(detail, dict) and isinstance(detail.get("code"), str) and isinstance(detail.get("message"), str):
            error = {"code": detail["code"], "message": detail["message"]}
        else:
            code = {400: "bad_request", 401: "not_authenticated", 404: "not_found",
                    422: "invalid_body"}.get(exc.status_code, "http_error")
            error = {"code": code, "message": "Request failed"}
        return JSONResponse({"error": error}, status_code=exc.status_code, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        malformed = any(error.get("type") == "json_invalid" for error in exc.errors())
        return JSONResponse({"error": {"code": "bad_request" if malformed else "invalid_body",
                                       "message": "Malformed JSON" if malformed else "Invalid request body"}},
                            status_code=400 if malformed else 422)

    @app.exception_handler(Exception)
    async def internal_error(request: Request, exc: Exception) -> JSONResponse:
        log.error("Lifelog request failed (%s)", type(exc).__name__)
        return JSONResponse({"error": {"code": "internal_error", "message": "Internal server error"}}, status_code=500)

    app.include_router(router, prefix="/api/lifelog")
    for name in ("qa", "backup"):
        try:
            module = importlib.import_module(f"{__package__}.{name}.api")
            app.include_router(module.router, prefix="/api/lifelog")
        except ImportError:
            log.info("Optional lifelog %s router unavailable", name)
    return app
