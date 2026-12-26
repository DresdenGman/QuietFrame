import pytest
from fastapi.testclient import TestClient

from quietframe.config import Settings
from quietframe.service import create_app

TOKEN = "secret"
POLE = {"kind": "obstacle", "confidence": 0.9, "distance_m": 1.0, "label": "pole"}
INVALID = [
    ({"kind": "obstacle", "confidence": 0.9, "distance": 1.0, "label": "pole"}, "distance"),
    ({"kind": "crosswalk", "confidence": True}, "confidence"),
    ({"kind": "crosswalk", "confidence": False}, "confidence"),
    ({**POLE, "distance_m": True}, "distance_m"),
    ({**POLE, "distance_m": False}, "distance_m"),
]


def client() -> TestClient:
    return TestClient(create_app(Settings(mode="hardware", device_ingest_token=TOKEN, locale="en")))


def post(path: str, payload: dict):
    headers = {"X-Device-Token": TOKEN, "X-Device-Id": "unit-1"}
    return client().post(path, json=payload, headers=headers)


@pytest.mark.parametrize("path", ["/api/observations", "/api/device/observations"])
@pytest.mark.parametrize(("payload", "field"), INVALID)
def test_http_names_the_rejected_field(path, payload, field):
    response = post(path, payload)
    assert response.status_code == 422
    assert [error["loc"] for error in response.json()["detail"]] == [["body", field]]


@pytest.mark.parametrize(("payload", "field"), INVALID)
def test_socket_names_the_rejected_field_and_stays_open(payload, field):
    with client().websocket_connect("/ws/observations") as socket:
        socket.send_json(payload)
        reply = socket.receive_json()
        assert reply["error"] == "invalid_observation"
        assert [error["loc"] for error in reply["detail"]] == [[field]]
        socket.send_json(POLE)
        assert socket.receive_json()["message"] == "Pole close."


@pytest.mark.parametrize("path", ["/api/observations", "/api/device/observations"])
@pytest.mark.parametrize(
    "payload",
    [POLE, {**POLE, "confidence": "0.9", "distance_m": "1.0"}, {**POLE, "confidence": 1, "distance_m": 1}],
)
def test_valid_numbers_are_still_accepted(path, payload):
    response = post(path, payload)
    assert response.status_code == 200
    assert response.json()["message"] == "Pole close."
