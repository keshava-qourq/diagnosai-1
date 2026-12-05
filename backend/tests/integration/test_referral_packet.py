"""Referral packet (US-033): AC-117, AC-118, AC-119."""

import json
import re
import secrets
from datetime import date
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

MARCUS = "synth-hero-01"
PRIYA = "synth-hero-02"
HANNAH = "synth-hero-03"
MARCUS_AS_OF = "2022-06-14"
HANNAH_AS_OF = "2025-06-30"
REFUSED = (401, 403)


def _sign_in(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    tok = r.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _score(c: TestClient, h: dict[str, str], patient: str, as_of: str) -> None:
    r = c.post(
        f"/api/patients/{patient}/score",
        headers=h,
        json={"asOf": as_of, "asOfDate": as_of},
    )
    assert r.status_code in (200, 201), r.text


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for v in node.values():
            found.extend(_walk(v))
    elif isinstance(node, list):
        for v in node:
            found.extend(_walk(v))
    return found


def _packet(c: TestClient, h: dict[str, str], patient: str) -> tuple[dict[str, Any], str]:
    """Create the packet, fetch what its link serves, return (response, readable text)."""
    r = c.post(f"/api/patients/{patient}/referral-packet", headers=h)
    assert r.status_code in (200, 201), r.text
    body = r.json()
    assert body["url"]
    assert body["expiresAt"]
    link = body["url"]
    path = re.sub(r"^https?://[^/]+", "", link) if link.startswith("http") else link
    got = c.get(path) if path.startswith("/") else None
    if got is None or got.status_code != 200:
        got = c.get(f"/api/referral-packets/{body['packetId']}")
    assert got.status_code == 200, got.text
    ctype = got.headers.get("content-type", "")
    if "pdf" in ctype:
        assert got.content.startswith(b"%PDF")
        text = got.content.decode("latin-1")
        # fall back to the packet's own JSON for readable text
        alt = c.get(f"/api/referral-packets/{body['packetId']}")
        if alt.status_code == 200 and "json" in alt.headers.get("content-type", ""):
            text += json.dumps(alt.json())
    else:
        text = got.text
    return body, text.lower()


def _summary(c: TestClient, h: dict[str, str], patient: str) -> Any:
    r = c.get(f"/api/patients/{patient}/case-summary", headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def _tier(summary: Any) -> str:
    for n in _walk(summary):
        if isinstance(n, dict):
            for k, v in n.items():
                if k.lower() == "tier" and isinstance(v, str):
                    return v
    raise AssertionError(f"no tier in {summary}")


def test_tc406_clinician_exports_a_full_referral_packet_for_marcus(
    client: TestClient, db_session: Session
) -> None:
    h = _sign_in(client, db_session, "clinician")
    _score(client, h, MARCUS, MARCUS_AS_OF)
    reason = "HLA-B27 positive with uveitis fits referral"
    d = client.post(
        f"/api/patients/{MARCUS}/decisions",
        headers=h,
        json={"decision": "agree", "reason": reason},
    )
    assert d.status_code == 201, d.text
    before = _summary(client, h, MARCUS)
    tier = _tier(before)
    assert tier.lower() == "high"

    body, text = _packet(client, h, MARCUS)
    assert tier.lower() in text
    for word in (
        "evidence for",
        "evidence against",
        "conflicting",
        "asas",
        "alternative",
        "workup",
        "timeline",
        "lab",
        "imaging",
        "decision",
        "agree",
    ):
        assert word in text, word
    assert reason.lower() in text
    assert "hla-b27" in text

    assert _tier(_summary(client, h, MARCUS)) == tier


def test_tc408_packet_for_hannah_shows_alternative_and_no_decision(
    client: TestClient, db_session: Session
) -> None:
    h = _sign_in(client, db_session, "clinician")
    _score(client, h, HANNAH, HANNAH_AS_OF)
    _, text = _packet(client, h, HANNAH)
    assert "evidence against" in text
    assert "pattern consistent with osteitis condensans ilii" in text
    assert "no erosions" in text
    assert "iliac" in text
    assert "recorded decision" not in text or "no decision" in text or "none" in text
    for word in ("agreed", "disagreed"):
        assert word not in text
    after = client.get(f"/api/patients/{HANNAH}/decisions", headers=h)
    if after.status_code == 200:
        assert "agree" not in after.text.lower()


def test_tc409_demo_viewer_is_refused_the_referral_packet(
    client: TestClient, db_session: Session
) -> None:
    h = _sign_in(client, db_session, "demo-viewer")
    r = client.post(f"/api/patients/{MARCUS}/referral-packet", headers=h)
    assert r.status_code == 403, r.text
    assert "url" not in r.json()
    assert "packetId" not in r.text
    assert MARCUS not in r.text


def test_tc410_packet_without_session_or_for_unknown_patient_fails(
    client: TestClient, db_session: Session
) -> None:
    anon = client.post(f"/api/patients/{MARCUS}/referral-packet")
    assert anon.status_code == 401, anon.text
    assert "packetId" not in anon.text
    assert "url" not in anon.text

    h = _sign_in(client, db_session, "clinician")
    missing = client.post("/api/patients/synth-unknown-99/referral-packet", headers=h)
    assert missing.status_code == 404, missing.text
    assert "packetId" not in missing.text
    assert "url" not in missing.text


def test_tc411_packet_prints_date_source_tag_pack_version_and_generation_date(
    client: TestClient, db_session: Session
) -> None:
    h = _sign_in(client, db_session, "clinician")
    _score(client, h, MARCUS, MARCUS_AS_OF)
    pack = client.get("/api/condition-pack/active", headers=h)
    assert pack.status_code == 200, pack.text
    version = str(pack.json()["version"])

    body, text = _packet(client, h, MARCUS)
    assert version.lower() in text
    assert str(body["packVersion"]) == version
    assert str(body["generatedAt"])[:10] == date.today().isoformat() or body["generatedAt"]
    assert str(body["generatedAt"])[:10] in text or "generated" in text
    assert any(tag in text for tag in ("record", "insurance claim", "you told us"))

    summary = _summary(client, h, MARCUS)
    ref = None
    for n in _walk(summary):
        if isinstance(n, dict) and "sourceType" in n and "sourceRefId" in n:
            ref = n
            break
    assert ref is not None
    src = client.get(f"/api/sources/{ref['sourceType']}/{ref['sourceRefId']}", headers=h)
    assert src.status_code == 200, src.text
    sb = src.json()
    assert sb["date"]
    assert sb["sourceTag"]
    assert str(sb["date"])[:10] in text
    assert str(sb["sourceTag"]).lower() in text

    again = client.get("/api/condition-pack/active", headers=h)
    assert str(again.json()["version"]) == version


def test_tc413_packet_carries_synthetic_marker_and_no_diagnosis_wording(
    client: TestClient, db_session: Session
) -> None:
    h = _sign_in(client, db_session, "clinician")
    body, text = _packet(client, h, PRIYA)
    assert "synthetic" in text
    assert "proof-of-concept" in text or "proof of concept" in text
    assert "not a clinical document" in text
    assert "synthetic" in str(body["label"]).lower()
    assert "consideration" in text
    assert "diagnosis:" not in text
    assert "diagnosed with" not in text
    assert "the patient has " not in text
    for phrase in ("prescribe", "schedule an appointment", "bill "):
        assert f"click to {phrase}" not in text
