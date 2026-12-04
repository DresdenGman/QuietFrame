from __future__ import annotations

import hmac
import json
import threading
from collections import OrderedDict
from dataclasses import asdict
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, ValidationError

from .config import Settings
from .guidance import GuidanceEngine, Observation
from .pipeline import analyze_frame, observation_to_dict
from .ratelimit import SlidingWindowRateLimiter
from .telemetry import EventLog
from .vision import VisionDependencyError, default_weights_path, opencv_available

MAX_FRAME_BYTES = 5_000_000
FRAME_TYPES = {"image/jpeg", "image/png", "image/webp", "application/octet-stream"}
MAX_DEVICE_ENGINES = 256
NOTICE = "Research prototype, not a certified navigation aid. Low confidence never becomes an instruction."

# The dashboard is a same-origin static page with no third-party assets.
DASHBOARD_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' blob: data:; media-src 'self' blob:; "
        "connect-src 'self'; style-src 'self'; script-src 'self'; object-src 'none'; "
        "base-uri 'none'; frame-ancestors 'none'"
    ),
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(self), microphone=(), geolocation=()",
}

try:
    PACKAGE_VERSION = version("ai-glasses-navigation-prototype")
except PackageNotFoundError:  # pragma: no cover - running from a source tree without install
    PACKAGE_VERSION = "0.1.0"


class ObservationPayload(BaseModel):
    kind: str = Field(pattern="^(traffic_light|obstacle|crosswalk)$")
    confidence: float = Field(ge=0, le=1)
    distance_m: float | None = Field(default=None, ge=0)
    light_state: str | None = Field(default=None, pattern="^(red|green|unknown)$")
    label: str | None = Field(default=None, max_length=80)


class _DeviceEngines:
    """One repeat-suppression history per device, so units never silence each other.

    Bounded: the least recently seen device is forgotten first.
    """

    def __init__(self, limit: int = MAX_DEVICE_ENGINES) -> None:
        self._limit = limit
        self._engines: OrderedDict[str, GuidanceEngine] = OrderedDict()

    def get(self, device_id: str) -> GuidanceEngine:
        engine = self._engines.get(device_id)
        if engine is None:
            engine = GuidanceEngine()
            self._engines[device_id] = engine
            while len(self._engines) > self._limit:
                self._engines.popitem(last=False)
        else:
            self._engines.move_to_end(device_id)
        return engine


def create_app(settings: Settings) -> FastAPI:
    app = FastAPI(
        title="QuietFrame navigation prototype",
        version=PACKAGE_VERSION,
        description=(
            "Research prototype — not a certified navigation aid. Observations below the "
            "confidence gate are returned as non-actionable status messages, never commands."
        ),
    )
    engine = GuidanceEngine()
    device_engines = _DeviceEngines()
    events = EventLog()
    lock = threading.Lock()
    device_limiter = SlidingWindowRateLimiter(settings.device_max_requests_per_minute)
    static_dir = Path(__file__).resolve().parent.parent / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    def respond(observation: Observation, assessor: GuidanceEngine) -> dict:
        with lock:
            guidance = assessor.assess(observation)
            event = events.record(observation, guidance)
        return {**asdict(guidance), "event": asdict(event)}

    @app.middleware("http")
    async def baseline_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        return response

    @app.get("/", include_in_schema=False)
    def root() -> FileResponse:
        return FileResponse(static_dir / "index.html", headers=DASHBOARD_HEADERS)

    @app.get("/api/health")
    def health() -> dict:
        weights = Path(settings.vision_weights) if settings.vision_weights else default_weights_path()
        return {
            "status": "ok",
            "version": PACKAGE_VERSION,
            "mode": settings.mode,
            "min_confidence": engine.min_confidence,
            "cooldown_seconds": engine.cooldown_seconds,
            "cloud_voice_enabled": settings.cloud_voice_enabled,
            "hardware_required": settings.mode == "hardware",
            "vision_backend": "opencv" if opencv_available() else "unavailable",
            "vision_detector": settings.vision_detector,
            "vision_weights_present": weights.is_file(),
            "tts": settings.tts,
            "certified_navigation_aid": False,
        }

    @app.get("/api/demo/scenarios")
    def demo_scenarios() -> list[dict]:
        return [
            {"kind": "traffic_light", "confidence": 0.96, "light_state": "red"},
            {"kind": "obstacle", "confidence": 0.89, "distance_m": 1.1, "label": "roadblock"},
            {"kind": "crosswalk", "confidence": 0.85},
            {"kind": "obstacle", "confidence": 0.40, "distance_m": 0.5, "label": "unknown object"},
        ]

    @app.post("/api/vision/frame")
    async def vision_frame(request: Request) -> dict:
        content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
        if content_type not in FRAME_TYPES:
            raise HTTPException(status_code=415, detail="Send one image/jpeg, image/png or image/webp frame")
        declared = request.headers.get("content-length", "")
        if declared.isdigit() and int(declared) > MAX_FRAME_BYTES:
            raise HTTPException(status_code=413, detail="Frame exceeds 5 MB")
        payload = await request.body()
        if not payload:
            raise HTTPException(status_code=400, detail="Empty frame")
        if len(payload) > MAX_FRAME_BYTES:
            raise HTTPException(status_code=413, detail="Frame exceeds 5 MB")
        def analyze():
            # Inference runs off the event loop; the lock keeps cooldown state consistent.
            with lock:
                result = analyze_frame(
                    payload,
                    engine,
                    detector=settings.vision_detector,
                    weights=settings.vision_weights,
                )
                event = (
                    events.record(result.observation, result.guidance)
                    if result.observation is not None
                    else None
                )
            return result, event

        try:
            result, event = await run_in_threadpool(analyze)
        except VisionDependencyError as error:
            raise HTTPException(status_code=503, detail=str(error)) from error
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        return {
            **asdict(result.guidance),
            "observations": [observation_to_dict(item) for item in result.observations],
            "event": asdict(event) if event is not None else None,
            "notice": NOTICE,
        }

    @app.post("/api/observations")
    def observe(payload: ObservationPayload) -> dict:
        return respond(Observation(**payload.model_dump()), engine)

    @app.post("/api/device/observations")
    def device_observe(
        payload: ObservationPayload,
        x_device_token: str | None = Header(default=None),
        x_device_id: str | None = Header(default=None, min_length=3, max_length=64),
    ) -> dict:
        if settings.mode != "hardware":
            raise HTTPException(status_code=403, detail="Device ingestion is disabled in demo mode")
        expected = settings.device_ingest_token
        if not expected or not x_device_token or not hmac.compare_digest(
            x_device_token.encode("utf-8"), expected.encode("utf-8"),
        ):
            raise HTTPException(status_code=401, detail="Invalid device token")
        if not x_device_id:
            raise HTTPException(status_code=400, detail="Missing device identifier")
        if not device_limiter.allow(x_device_id):
            raise HTTPException(status_code=429, detail="Device observation rate limit exceeded")
        return respond(Observation(**payload.model_dump()), device_engines.get(x_device_id))

    @app.get("/api/events")
    def recent_events(limit: int = Query(default=20, ge=1, le=100)) -> list[dict]:
        return events.recent(limit)

    @app.delete("/api/events", status_code=204)
    def clear_events() -> None:
        """Clear the in-memory history and the dashboard's repeat-suppression memory."""
        with lock:
            events.clear()
            engine.reset()

    @app.websocket("/ws/observations")
    async def observation_socket(ws: WebSocket) -> None:
        await ws.accept()
        try:
            while True:
                raw = await ws.receive_text()
                try:
                    payload = ObservationPayload.model_validate(json.loads(raw))
                except json.JSONDecodeError:
                    await ws.send_json({"error": "invalid_json", "detail": "Send one JSON object per message"})
                    continue
                except ValidationError as error:
                    await ws.send_json({
                        "error": "invalid_observation",
                        "detail": error.errors(include_url=False, include_context=False, include_input=False),
                    })
                    continue
                await ws.send_json(respond(Observation(**payload.model_dump()), engine))
        except WebSocketDisconnect:
            return

    return app

