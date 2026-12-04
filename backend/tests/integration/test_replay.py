"""Replay (US-013): GET /api/patients/{patient_id}/replay."""

import json
import re
from typing import Any

from fastapi.testclient import TestClient

DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def _replay(c: TestClient, patient: str) -> Any:
    response = c.get(f"/api/patients/{patient}/replay")
    assert response.status_code == 200, response.text
    return response.json()


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _tier(data: Any, word: str) -> Any:
    """The smallest object that names the tier, or the value under a key naming it."""
    best: Any = None
    for node in _walk(data):
        if not isinstance(node, dict):
            continue
        for key, value in node.items():
            if word in str(key).lower() and isinstance(value, (dict, list)):
                if best is None or len(json.dumps(value)) < len(json.dumps(best)):
                    best = value
        own = " ".join(str(v) for v in node.values() if not isinstance(v, (dict, list))).lower()
        if re.search(rf"\b{word}\b", own):
            if best is None or len(json.dumps(node)) < len(json.dumps(best)):
                best = node
    return best


def _blob(node: Any) -> str:
    return json.dumps(node)


def test_tc188_replay_returns_earliest_moderate_and_high_with_evidence(
    auth_client: TestClient,
) -> None:
    data = _replay(auth_client, "synth-hero-01")
    moderate = _tier(data, "moderate")
    high = _tier(data, "high")
    assert moderate is not None and high is not None
    assert "2020-09-14" in _blob(moderate)
    assert "2021-03-03" not in _blob(moderate)
    assert "2019-02-12" in _blob(moderate)
    assert "2020-08-05" in _blob(moderate)
    assert "2021-03-03" in _blob(high)
    assert "2020-09-14" in _blob(high)
    assert "2022-01-14" not in _blob(high)


def test_tc189_replay_never_reaches_high(auth_client: TestClient) -> None:
    data = _replay(auth_client, "synth-hero-02")
    moderate = _tier(data, "moderate")
    assert moderate is not None
    assert "2021-10-02" in _blob(moderate)
    high = _tier(data, "high")
    if high is not None:
        assert not DATE.search(_blob(high)), high


def test_tc190_replay_for_unknown_patient_is_refused(auth_client: TestClient) -> None:
    response = auth_client.get("/api/patients/synth-unknown-999/replay")
    assert response.status_code == 404, response.text


def test_tc192_lead_time_is_earliest_tier_date_to_diagnosis(auth_client: TestClient) -> None:
    data = _replay(auth_client, "synth-hero-01")
    text = _blob(data)
    assert "2023-06-10" in text
    assert "2020-09-14" in text
    days = [
        v
        for n in _walk(data)
        if isinstance(n, dict)
        for k, v in n.items()
        if "lead" in str(k).lower() and "day" in str(k).lower()
    ]
    assert 999 in days or "999" in text


def test_tc193_no_lead_time_without_diagnosis_date(auth_client: TestClient) -> None:
    data = _replay(auth_client, "synth-hero-02")
    assert "2021-10-02" in _blob(data)
    for node in _walk(data):
        if isinstance(node, dict):
            for key, value in node.items():
                if "lead" in str(key).lower() and "day" in str(key).lower():
                    assert value is None, (key, value)
    assert not re.search(r"\b\d+\s+days\b", _blob(data).lower())
