"""Case summary (US-024): top card, Marcus, one-page sections and consideration wording."""

import json
import re
import secrets
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

ANNA = "synth-test-07"
TOM = "synth-test-08"
MARCUS = "synth-hero-01"
HANNAH = "synth-hero-03"
LUIS = "synth-hero-05"
FORBIDDEN = (
    "prescribe",
    "prescription",
    "order a ",
    "schedule an appointment",
    "book an appointment",
    "billing code",
    "bill the",
    "start treatment",
    "initiate treatment",
)


def _sign_in(client: TestClient, db_session: Session) -> dict[str, str]:
    email = f"clinician-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role="clinician")
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _load(client: TestClient, headers: dict[str, str], *patients: str) -> None:
    keys = [f"synthetic-bundle-{p.replace('-', '')}.json" for p in patients]
    response = client.post("/api/ingest/bundles", headers=headers, json={"s3Keys": keys})
    assert response.status_code == 200, response.text


def _summary(client: TestClient, headers: dict[str, str], patient: str) -> Any:
    response = client.get(f"/api/patients/{patient}/case-summary", headers=headers)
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


def _text(node: Any) -> str:
    return json.dumps(node).lower()


def _find(data: Any, *keys: str) -> Any:
    for item in _walk(data):
        if isinstance(item, dict):
            for key in keys:
                if key in item:
                    return item[key]
    return None


def _evidence(summary: Any) -> list[Any]:
    items = _find(summary, "evidenceItems", "topEvidence", "evidenceFor")
    assert isinstance(items, list), summary
    return items


def _has_key(item: Any, part: str) -> bool:
    return isinstance(item, dict) and any(
        part in k.lower() and v not in (None, "", []) for k, v in item.items()
    )


def _assert_card(summary: Any) -> None:
    assert _find(summary, "tier"), summary
    assert _find(summary, "asOf", "asOfDate"), summary
    assert _find(summary, "packVersion", "conditionPackVersion", "version"), summary


def _assert_consideration(summary: Any) -> None:
    text = _text(summary)
    assert "consideration" in text
    assert "synthetic" in text
    assert not re.search(r"\bpatient has (axial|ankylosing|a diagnosis)", text)
    assert "diagnosis of" not in text
    assert "diagnosed with" not in text
    for word in FORBIDDEN:
        assert word not in text, word


def test_tc238_top_card_has_five_dated_tagged_items(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    _load(client, headers, ANNA)
    pack = client.get("/api/condition-pack/active", headers=headers)
    assert pack.status_code == 200, pack.text
    version = str(pack.json()["version"])

    summary = _summary(client, headers, ANNA)
    _assert_card(summary)
    assert "2025-03-01" in _text(summary)
    assert str(_find(summary, "packVersion", "conditionPackVersion")) == version
    items = _evidence(summary)
    assert len(items) == 5
    for item in items:
        assert _has_key(item, "date"), item
        assert _has_key(item, "source"), item


def test_tc240_fewer_than_five_items_are_not_padded(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    _load(client, headers, TOM)
    summary = _summary(client, headers, TOM)
    _assert_card(summary)
    assert "2025-03-01" in _text(summary)
    items = _evidence(summary)
    assert len(items) == 2
    for item in items:
        assert _has_key(item, "date"), item
        assert _has_key(item, "source"), item


def test_tc241_case_summary_refused_without_session(client: TestClient) -> None:
    response = client.get(f"/api/patients/{ANNA}/case-summary")
    assert response.status_code == 401, response.text
    assert "tier" not in response.text.lower()
    assert "evidence" not in response.text.lower()


def test_tc242_marcus_is_high_with_four_key_items(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session)
    as_of = "2022-06-14"
    scored = client.post(
        f"/api/patients/{MARCUS}/score",
        headers=headers,
        json={"asOf": as_of, "asOfDate": as_of},
    )
    assert scored.status_code in (200, 201), scored.text
    assert as_of in scored.text

    summary = _summary(client, headers, MARCUS)
    assert str(_find(summary, "tier")).strip().lower() == "high"
    assert as_of in _text(summary)
    items = _evidence(summary)
    assert 0 < len(items) <= 5
    text = _text(items)
    assert "back pain" in text
    assert "nsaid" in text
    assert "hla-b27" in text
    assert "uveitis" in text


def test_tc244_one_response_holds_all_review_sections(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    _load(client, headers, ANNA)
    summary = _summary(client, headers, ANNA)
    assert _find(summary, "tier")
    assert _evidence(summary)
    against = _find(summary, "evidenceAgainst", "counterEvidence")
    assert against
    assert "crp" in _text(against)
    criteria = _find(summary, "criteria")
    assert criteria
    ctext = _text(criteria)
    assert any(s in ctext for s in ("met", "not met", "unknown"))
    workup = _find(summary, "suggestedWorkup", "workup")
    assert workup
    assert len(_text(workup)) > 10


def test_tc246_insufficient_history_has_all_sections_and_what_we_need(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    _load(client, headers, LUIS)
    summary = _summary(client, headers, LUIS)
    tiers = [
        v.strip().lower()
        for item in _walk(summary)
        if isinstance(item, dict)
        for k, v in item.items()
        if "tier" in k.lower() and isinstance(v, str)
    ]
    assert tiers
    assert all(t == "insufficient history" for t in tiers), tiers
    assert _find(summary, "evidenceItems", "topEvidence", "evidenceFor") is not None
    against = _find(summary, "evidenceAgainst", "counterEvidence")
    assert against is not None
    assert _find(summary, "criteria") is not None
    need = _find(summary, "whatWeNeed", "what_we_need", "whatWeNeedList")
    assert need
    assert len(need) > 0


def test_tc247_disagree_without_reason_is_refused(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session)
    _load(client, headers, ANNA)
    response = client.post(
        f"/api/patients/{ANNA}/decisions",
        headers=headers,
        json={"decision": "disagree", "reason": ""},
    )
    assert response.status_code in (400, 422), response.text
    assert "reason" in response.text.lower()
    listed = client.get(f"/api/patients/{ANNA}/decisions", headers=headers)
    if listed.status_code == 200:
        body = listed.json()
        rows = body.get("items", body) if isinstance(body, dict) else body
        assert not rows


def test_tc248_marcus_summary_is_a_consideration_only(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    as_of = "2022-06-14"
    scored = client.post(
        f"/api/patients/{MARCUS}/score",
        headers=headers,
        json={"asOf": as_of, "asOfDate": as_of},
    )
    assert scored.status_code in (200, 201), scored.text
    summary = _summary(client, headers, MARCUS)
    _assert_consideration(summary)


def test_tc249_look_alike_alternative_is_worded_as_a_possibility(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    as_of = "2025-06-30"
    scored = client.post(
        f"/api/patients/{HANNAH}/score",
        headers=headers,
        json={"asOf": as_of, "asOfDate": as_of},
    )
    assert scored.status_code in (200, 201), scored.text
    summary = _summary(client, headers, HANNAH)
    alternatives = _find(summary, "alternatives", "lookAlikes", "look_alikes")
    assert "pattern consistent with osteitis condensans ilii" in _text(alternatives)
    _assert_consideration(summary)


PRIYA = "synth-hero-02"
ACTION_WORDS = ("prescri", "schedul", "bill", "appointment", "placeorder", "ordertest")


def _sign_in_role(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _score_at(client: TestClient, headers: dict[str, str], patient: str, as_of: str) -> None:
    scored = client.post(
        f"/api/patients/{patient}/score",
        headers=headers,
        json={"asOf": as_of, "asOfDate": as_of},
    )
    assert scored.status_code in (200, 201), scored.text


def _workup(summary: Any) -> Any:
    workup = _find(summary, "suggestedWorkup", "workup")
    assert workup, summary
    return workup


def _reasons(workup: Any) -> list[Any]:
    found = []
    for item in _walk(workup):
        if isinstance(item, dict):
            for key, value in item.items():
                if "reason" in key.lower():
                    found.append(value)
    return found


def _assert_reasons(workup: Any) -> None:
    reasons = _reasons(workup)
    assert len(reasons) >= 2, workup
    for reason in reasons:
        assert isinstance(reason, str) and reason.strip(), workup


def test_tc286_high_patient_workup_items_each_have_a_reason(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    _score_at(client, headers, MARCUS, "2022-06-14")
    summary = _summary(client, headers, MARCUS)
    assert str(_find(summary, "tier")).strip().lower() == "high"
    workup = _workup(summary)
    text = _text(workup)
    assert "magnetic resonance" in text or "mri" in text
    assert "sacroiliac" in text
    assert "rheumatology" in text
    _assert_reasons(workup)


def test_tc288_moderate_patient_workup_items_each_have_a_reason(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    _load(client, headers, PRIYA)
    summary = _summary(client, headers, PRIYA)
    assert str(_find(summary, "tier")).strip().lower() == "moderate"
    workup = _workup(summary)
    text = _text(workup)
    assert "crp" in text
    assert "esr" in text
    _assert_reasons(workup)


def test_tc289_demo_viewer_cannot_read_the_suggested_workup(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in_role(client, db_session, "demo-viewer")
    response = client.get(f"/api/patients/{MARCUS}/case-summary", headers=headers)
    assert response.status_code in (401, 403), response.text
    body = response.text.lower()
    assert "workup" not in body
    assert "reason" not in body
    assert "high" not in body
    assert "tier" not in body


def _entries_about(node: Any, needle: str, path: tuple[str, ...] = ()) -> list[Any]:
    found = []
    if isinstance(node, dict):
        own = " ".join(str(v) for v in node.values() if not isinstance(v, (dict, list))).lower()
        if needle in own:
            found.append((path, node))
        for key, value in node.items():
            found.extend(_entries_about(value, needle, (*path, str(key).lower())))
    elif isinstance(node, list):
        for value in node:
            found.extend(_entries_about(value, needle, path))
    return found


def test_tc290_performed_test_is_shown_as_done_with_date_and_result(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    _score_at(client, headers, MARCUS, "2022-06-14")
    summary = _summary(client, headers, MARCUS)
    workup = _workup(summary)

    hla = _entries_about(workup, "hla-b27")
    assert hla, workup
    for path, entry in hla:
        text = _text(entry)
        marker = " ".join(path) + text
        assert any(w in marker for w in ("done", "already", "performed", "completed")), entry
        assert "2022-03-14" in text or "14 march 2022" in text, entry
        assert "positive" in text, entry

    mri = _entries_about(workup, "sacroiliac")
    assert mri, workup
    assert any(
        not any(w in " ".join(p) + _text(e) for w in ("done", "already", "performed"))
        for p, e in mri
    ), mri


def test_tc292_workup_is_a_suggestion_with_no_order_or_billing_action(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    _score_at(client, headers, MARCUS, "2022-06-14")
    summary = _summary(client, headers, MARCUS)
    _workup(summary)
    _assert_consideration(summary)
    for item in _walk(summary):
        if isinstance(item, dict):
            for key in item:
                flat = key.lower().replace("_", "")
                for word in ACTION_WORDS:
                    assert word not in flat, key
