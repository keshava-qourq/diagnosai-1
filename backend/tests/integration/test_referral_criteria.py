"""Referral criteria (US-009): ASAS entry criterion and flags, SPARTAN points, unknown status.

Covers POST /api/patients/{id}/score and GET /api/patients/{id}/case-summary.
"""

import json
from typing import Any

from fastapi.testclient import TestClient

AS_OF = "2023-06-30"


def _load(c: TestClient, patient: str) -> None:
    key = f"synthetic-bundle-{patient.replace('-', '')}.json"
    response = c.post("/api/ingest/bundles", json={"s3Keys": [key]})
    assert response.status_code == 200, response.text


def _score(c: TestClient, patient: str) -> None:
    response = c.post(f"/api/patients/{patient}/score", json={"asOf": AS_OF, "asOfDate": AS_OF})
    assert response.status_code in (200, 201), response.text


def _summary(c: TestClient, patient: str) -> Any:
    response = c.get(f"/api/patients/{patient}/case-summary", params={"asOf": AS_OF})
    assert response.status_code == 200, response.text
    return response.json()


def _prepare(c: TestClient, patient: str) -> Any:
    _load(c, patient)
    _score(c, patient)
    return _summary(c, patient)


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _own_text(node: dict[str, Any]) -> str:
    parts = [str(k) for k in node] + [
        str(v) for v in node.values() if not isinstance(v, (dict, list))
    ]
    return " ".join(parts).lower()


def _section(data: Any, word: str) -> Any:
    """The value under the first key whose name contains `word`."""
    for node in _walk(data):
        if isinstance(node, dict):
            for key, value in node.items():
                if word in str(key).lower():
                    return value
    return None


def _entry(data: Any, *words: str) -> dict[str, Any]:
    """The smallest object that names the criterion by one of `words`."""
    best: dict[str, Any] | None = None
    for node in _walk(data):
        if not isinstance(node, dict):
            continue
        own = " ".join(str(v) for v in node.values() if not isinstance(v, (dict, list))).lower()
        if any(w in own for w in words):
            if best is None or len(json.dumps(node)) < len(json.dumps(best)):
                best = node
    assert best is not None, f"no entry for {words} in {data}"
    return best


def _status(entry: dict[str, Any]) -> str:
    text = " ".join(
        str(v)
        for k, v in entry.items()
        if str(k).lower() in ("status", "result", "state", "met", "outcome")
    ).lower()
    if not text:
        text = json.dumps(entry).lower()
    text = text.replace("_", " ")
    if "unknown" in text:
        return "unknown"
    if "not met" in text or text.strip() == "false":
        return "not met"
    if "met" in text or text.strip() == "true":
        return "met"
    return "?"


def _blob(node: Any) -> str:
    return json.dumps(node).lower()


def _spartan(data: Any) -> Any:
    section = _section(data, "spartan")
    assert section is not None, f"no SPARTAN section in {data}"
    return section


def _points(section: Any, *words: str) -> int:
    entry = _entry(section, *words)
    for key, value in entry.items():
        if "point" in str(key).lower() and isinstance(value, (int, float)):
            return int(value)
    raise AssertionError(f"no points for {words} in {entry}")


def _total(section: Any) -> int:
    for node in _walk(section):
        if isinstance(node, dict):
            for key, value in node.items():
                if "total" in str(key).lower() and isinstance(value, (int, float)):
                    return int(value)
    raise AssertionError(f"no total in {section}")


def _reached(section: Any) -> bool:
    for node in _walk(section):
        if isinstance(node, dict):
            for key, value in node.items():
                if "reached" in str(key).lower() and isinstance(value, bool):
                    return value
    text = _blob(section).replace("_", " ")
    assert "reached" in text, f"threshold not stated in {section}"
    return "not reached" not in text and "not met" not in text


def test_tc198_asas_entry_met_with_dates_and_flags(auth_client: TestClient) -> None:
    summary = _prepare(auth_client, "P-A01")
    asas = _section(summary, "asas")
    assert asas is not None
    entry = _entry(asas, "entry")
    assert _status(entry) == "met"
    blob = _blob(entry)
    assert "2023-01-12" in blob
    assert "2023-04-20" in blob
    assert _status(_entry(asas, "hla")) == "met"
    assert _status(_entry(asas, "crp")) == "not met"
    assert _status(_entry(asas, "imaging", "sacroiliac")) == "unknown"


def test_tc200_asas_entry_not_met_when_onset_after_45(auth_client: TestClient) -> None:
    summary = _prepare(auth_client, "P-A02")
    entry = _entry(_section(summary, "asas"), "entry")
    assert _status(entry) == "not met"
    assert "49" in _blob(entry)


def test_tc202_asas_entry_not_met_when_pain_under_3_months(auth_client: TestClient) -> None:
    summary = _prepare(auth_client, "P-A03")
    entry = _entry(_section(summary, "asas"), "entry")
    assert _status(entry) == "not met"
    blob = _blob(entry)
    assert "3 months" in blob or "three months" in blob or "duration" in blob


def test_tc204_spartan_points_total_threshold_reached(auth_client: TestClient) -> None:
    active = auth_client.get("/api/condition-pack/active")
    assert active.status_code == 200, active.text
    body = active.json()
    assert body["name"] and body["version"] and body["checksum"]

    section = _spartan(_prepare(auth_client, "P-S01"))
    assert _points(section, "back pain") == 3
    assert _points(section, "hla") == 2
    assert _points(section, "crp") == 1
    assert _points(section, "uveitis") == 0
    assert _total(section) == 6
    assert _reached(section) is True


def test_tc206_spartan_threshold_not_reached(auth_client: TestClient) -> None:
    section = _spartan(_prepare(auth_client, "P-S02"))
    assert _points(section, "back pain") == 3
    assert _points(section, "hla") == 0
    assert _points(section, "crp") == 0
    assert _points(section, "uveitis") == 0
    assert _total(section) == 3
    assert _reached(section) is False


def test_tc207_spartan_follows_configured_threshold(auth_client: TestClient) -> None:
    section = _spartan(_prepare(auth_client, "P-S02"))
    assert _total(section) == 3
    assert _reached(section) is False

    name = "pack-spartan-threshold-3.yaml"
    reload = auth_client.post(
        "/api/condition-pack/reload",
        json={"s3Key": name, "file": name, "fileName": name, "path": name},
    )
    assert reload.status_code == 200, reload.text

    _score(auth_client, "P-S02")
    after = _spartan(_summary(auth_client, "P-S02"))
    assert _total(after) == 3
    assert _points(after, "back pain") == 3
    assert _reached(after) is True


def test_tc208_missing_data_criteria_are_unknown(auth_client: TestClient) -> None:
    summary = _prepare(auth_client, "P-U01")
    asas = _section(summary, "asas")
    for words in (("hla",), ("crp",), ("imaging", "sacroiliac")):
        entry = _entry(asas, *words)
        assert _status(entry) == "unknown", entry
        assert "data not available" in _blob(entry).replace("_", " ").replace("—", "") or (
            "not available" in _blob(entry)
        )


def test_tc210_negative_result_is_not_met_absent_is_unknown(auth_client: TestClient) -> None:
    summary = _prepare(auth_client, "P-U02")
    asas = _section(summary, "asas")
    assert _status(_entry(asas, "hla")) == "not met"
    crp = _entry(asas, "crp")
    assert _status(crp) == "unknown"
    assert "not available" in _blob(crp)
