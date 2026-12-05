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


def _clinician(client: TestClient, db_session: Any, role: str = "clinician") -> dict[str, str]:
    import secrets
    from uuid import uuid4

    from app.auth import ensure_user

    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _score_as(c: TestClient, h: dict[str, str], patient: str, as_of: str) -> None:
    response = c.post(
        f"/api/patients/{patient}/score", headers=h, json={"asOf": as_of, "asOfDate": as_of}
    )
    assert response.status_code in (200, 201), response.text


def _summary_as(c: TestClient, h: dict[str, str], patient: str) -> Any:
    response = c.get(f"/api/patients/{patient}/case-summary", headers=h)
    assert response.status_code == 200, response.text
    return response.json()


def _items(section: Any) -> list[dict[str, Any]]:
    keys = ("status", "result", "state", "outcome")
    return [
        n for n in _walk(section) if isinstance(n, dict) and any(str(k).lower() in keys for k in n)
    ]


def test_tc311_every_criterion_has_status_and_evidence(client: TestClient, db_session: Any) -> None:
    h = _clinician(client, db_session)
    _score_as(client, h, "synth-hero-01", "2023-03-01")
    summary = _summary_as(client, h, "synth-hero-01")
    asas_items = _items(_section(summary, "asas"))
    spartan_items = _items(_section(summary, "spartan"))
    assert asas_items, summary
    assert spartan_items or _section(summary, "spartan") is not None
    for item in asas_items + spartan_items:
        status = _status(item)
        assert status in ("met", "not met", "unknown"), item
        own = _own_text(item)
        if status == "unknown":
            assert "not available" in own or "never" in own or "not asked" in own, item
        else:
            assert len(json.dumps(item)) > len(status) + 20, item


def test_tc313_criteria_without_data_are_unknown_not_not_met(
    client: TestClient, db_session: Any
) -> None:
    h = _clinician(client, db_session)
    _score_as(client, h, "synth-hero-04", "2025-03-01")
    asas = _section(_summary_as(client, h, "synth-hero-04"), "asas")
    hla = _entry(asas, "hla")
    assert _status(hla) == "unknown", hla
    assert "not available" in _blob(hla)
    for item in _items(asas):
        if "not available" in _blob(item) or "not asked" in _blob(item):
            assert _status(item) == "unknown", item


def test_tc314_demo_viewer_cannot_read_criteria(client: TestClient, db_session: Any) -> None:
    h = _clinician(client, db_session, "demo-viewer")
    response = client.get("/api/patients/synth-hero-01/case-summary", headers=h)
    assert response.status_code in (401, 403), response.text
    body = response.text
    assert "synth-hero-01" not in body
    assert "asas" not in body.lower()
    assert "spartan" not in body.lower()
    assert "evidence" not in body.lower()


def test_tc315_unknown_criteria_name_what_resolves_them(
    client: TestClient, db_session: Any
) -> None:
    h = _clinician(client, db_session)
    _score_as(client, h, "synth-hero-05", "2025-03-01")
    asas = _section(_summary_as(client, h, "synth-hero-05"), "asas")
    hla = _entry(asas, "hla")
    assert _status(hla) == "unknown", hla
    assert "never ordered" in _blob(hla)
    morning = _entry(asas, "morning stiffness")
    assert _status(morning) == "unknown", morning
    assert "not asked" in _blob(morning)
    for item in _items(asas):
        if _status(item) == "unknown":
            assert len(_blob(item)) > 40, item


def test_tc317_answering_intake_resolves_unknown(client: TestClient, db_session: Any) -> None:
    h = _clinician(client, db_session)
    link = client.post(
        "/api/patients/synth-hero-05/links",
        headers=h,
        json={"kind": "invite", "expiresInHours": 168},
    )
    assert link.status_code == 201, link.text
    tok = link.json()["token"]
    answer = client.post(
        f"/api/portal/{tok}/intake/answers",
        json={"questionId": "morning-stiffness", "answer": "60 minutes"},
    )
    assert answer.status_code in (200, 201), answer.text
    asas = _section(_summary_as(client, h, "synth-hero-05"), "asas")
    morning = _entry(asas, "morning stiffness")
    assert _status(morning) in ("met", "not met"), morning
    assert "not asked" not in _blob(morning)
    hla = _entry(asas, "hla")
    assert _status(hla) == "unknown", hla
    assert "never ordered" in _blob(hla)


def _spartan_items(section: Any) -> list[dict[str, Any]]:
    return [
        n
        for n in _walk(section)
        if isinstance(n, dict)
        and any("point" in str(k).lower() and isinstance(v, (int, float)) for k, v in n.items())
    ]


def _item_points(item: dict[str, Any]) -> int:
    for k, v in item.items():
        if "point" in str(k).lower() and isinstance(v, (int, float)):
            return int(v)
    raise AssertionError(item)


def test_tc318_spartan_total_items_and_threshold(client: TestClient, db_session: Any) -> None:
    h = _clinician(client, db_session)
    _score_as(client, h, "synth-hero-01", "2023-03-01")
    section = _spartan(_summary_as(client, h, "synth-hero-01"))
    items = [i for i in _spartan_items(section) if not any("total" in str(k).lower() for k in i)]
    assert items, section
    assert sum(_item_points(i) for i in items) == _total(section)
    assert "6" in _blob(section)
    threshold = [
        v
        for n in _walk(section)
        if isinstance(n, dict)
        for k, v in n.items()
        if "threshold" in str(k).lower() and isinstance(v, (int, float))
    ]
    assert 6 in threshold
    assert isinstance(_reached(section), bool)


def test_tc320_threshold_follows_pack(client: TestClient, db_session: Any) -> None:
    h = _clinician(client, db_session)
    _score_as(client, h, "synth-hero-01", "2023-03-01")
    before = _spartan(_summary_as(client, h, "synth-hero-01"))
    name = "axspa-pack-v1-threshold8.yaml"
    reload = client.post(
        "/api/condition-pack/reload",
        headers=h,
        json={"s3Key": name, "file": name, "fileName": name, "path": name},
    )
    assert reload.status_code == 200, reload.text
    _score_as(client, h, "synth-hero-01", "2023-03-01")
    after = _spartan(_summary_as(client, h, "synth-hero-01"))
    threshold = [
        v
        for n in _walk(after)
        if isinstance(n, dict)
        for k, v in n.items()
        if "threshold" in str(k).lower() and isinstance(v, (int, float))
    ]
    assert 8 in threshold
    assert _total(after) == _total(before)
    assert _reached(after) is (_total(after) >= 8)


def test_tc210_negative_result_is_not_met_absent_is_unknown(auth_client: TestClient) -> None:
    summary = _prepare(auth_client, "P-U02")
    asas = _section(summary, "asas")
    assert _status(_entry(asas, "hla")) == "not met"
    crp = _entry(asas, "crp")
    assert _status(crp) == "unknown"
    assert "not available" in _blob(crp)
