"""Evidence against and conflicting labels (US-025): AC-089 to AC-092."""

import json
import secrets
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

AS_OF = "2025-06-30"
PRIYA = "synth-hero-02"
HANNAH = "synth-hero-03"
OMAR = "synth-test-01"
REFUSED = (401, 403)


def _sign_in(client: TestClient, db_session: Session, role: str = "clinician") -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _summary(client: TestClient, headers: dict[str, str], patient: str) -> Any:
    scored = client.post(
        f"/api/patients/{patient}/score",
        headers=headers,
        json={"asOf": AS_OF, "asOfDate": AS_OF},
    )
    assert scored.status_code in (200, 201), scored.text
    response = client.get(f"/api/patients/{patient}/case-summary", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _find(data: Any, *keys: str) -> Any:
    if isinstance(data, dict):
        for key in keys:
            if key in data:
                return data[key]
        for value in data.values():
            found = _find(value, *keys)
            if found is not None:
                return found
    elif isinstance(data, list):
        for value in data:
            found = _find(value, *keys)
            if found is not None:
                return found
    return None


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _blob(node: Any) -> str:
    return json.dumps(node).lower()


def _against(summary: Any) -> Any:
    return _find(summary, "evidenceAgainst", "counterEvidence", "counter_evidence")


def _items(summary: Any) -> list[dict[str, Any]]:
    against = _against(summary)
    if isinstance(against, dict):
        inner = _find(against, "items", "evidence")
        against = inner if isinstance(inner, list) else []
    assert isinstance(against, list), summary
    return [i for i in against if isinstance(i, dict)]


def _refs(item: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        n for n in _walk(item) if isinstance(n, dict) and "sourceType" in n and "sourceRefId" in n
    ]


def _has_date(item: dict[str, Any]) -> bool:
    return any("date" in n and n["date"] for n in _walk(item) if isinstance(n, dict))


def _pick(items: list[dict[str, Any]], *words: str) -> dict[str, Any]:
    for item in items:
        text = _blob(item)
        if any(w in text for w in words):
            return item
    raise AssertionError(f"no evidence against item with {words}: {items}")


def _open(client: TestClient, headers: dict[str, str], item: dict[str, Any]) -> Any:
    refs = _refs(item)
    assert refs, item
    ref = refs[0]
    response = client.get(f"/api/sources/{ref['sourceType']}/{ref['sourceRefId']}", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def test_tc334_flagged_patient_with_counter_evidence_shows_section(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    summary = _summary(client, headers, PRIYA)
    items = _items(summary)
    assert len(items) >= 1, summary
    for item in items:
        assert _has_date(item), item


def test_tc335_no_counter_evidence_is_stated_explicitly(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    summary = _summary(client, headers, OMAR)
    against = _against(summary)
    assert against not in (None, "", [], {}), summary
    text = _blob(against)
    assert "no counter-evidence" in text or "no counter evidence" in text, against


def test_tc336_demo_viewer_cannot_read_evidence_against(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "demo-viewer")
    response = client.get(f"/api/patients/{PRIYA}/case-summary", headers=headers)
    assert response.status_code in REFUSED, response.text
    assert "vidence" not in response.text
    assert "tier" not in response.text.lower()


def test_tc339_priya_conflicting_labels_and_plain_statements(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    summary = _summary(client, headers, PRIYA)
    labels = _find(summary, "conflictingLabels", "conflicting_labels")
    assert isinstance(labels, list) and labels, summary
    fibro = next(x for x in labels if "fibromyalgia" in _blob(x))
    anxiety = next(x for x in labels if "anxiety" in _blob(x))
    assert "2019-03-14" in _blob(fibro) or "14 march 2019" in _blob(fibro)
    assert "2020-09-02" in _blob(anxiety) or "2 september 2020" in _blob(anxiety)
    text = _blob(summary)
    assert "hla-b27" in text and "crp" in text
    assert "do not rule out" in text
    assert "axspa" in text
    assert "heel pain" in text
    assert "nsaid response" in text
    assert "fit fibromyalgia poorly" in text


def test_tc341_hannah_five_items_each_have_a_source(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    items = _items(_summary(client, headers, HANNAH))
    picked = [
        _pick(items, "delivery", "postpartum"),
        _pick(items, "iliac"),
        _pick(items, "erosion"),
        _pick(items, "crp"),
        _pick(items, "standing"),
    ]
    for item in picked:
        assert _refs(item), item
        assert _has_date(item), item


def test_tc343_evidence_against_items_resolve_to_sources(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    items = _items(_summary(client, headers, HANNAH))

    mri = _open(client, headers, _pick(items, "iliac"))
    assert mri["text"]
    assert mri["date"]
    assert mri["sourceTag"]
    assert mri["quoteOffsets"]

    onset = _open(client, headers, _pick(items, "delivery", "postpartum"))
    assert onset["question"]
    assert onset["answer"]
    assert onset["date"]
    assert onset["sourceTag"]

    crp = _open(client, headers, _pick(items, "crp"))
    assert crp["date"]
    assert crp["sourceTag"]
    assert crp["rawValues"]


def test_tc344_unknown_source_reference_is_refused(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session)
    response = client.get("/api/sources/report/does-not-exist-999", headers=headers)
    assert response.status_code == 404, response.text
    assert "rawValues" not in response.text
    assert "sourceTag" not in response.text
    assert "quoteOffsets" not in response.text
