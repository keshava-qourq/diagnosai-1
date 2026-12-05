"""Named alternatives on the case summary (US-027): Hannah, Dana, wording and look-alike limit."""

import json
import re
import secrets
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

HANNAH = "synth-hero-03"
DANA = "synth-hero-06"
OCI = "pattern consistent with osteitis condensans ilii"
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


def _alternatives(summary: Any) -> list[Any]:
    alts = _find(summary, "alternatives", "namedAlternatives", "lookAlikes", "look_alikes")
    assert isinstance(alts, list) and alts, summary
    return alts


def _alt_with(alts: list[Any], needle: str) -> Any:
    for alt in alts:
        if needle in _text(alt):
            return alt
    raise AssertionError(f"{needle} not named in {alts}")


def _supporting(alt: Any) -> list[Any]:
    assert isinstance(alt, dict), alt
    for key, value in alt.items():
        if "support" in key.lower() or "evidence" in key.lower():
            assert isinstance(value, list), alt
            return value
    raise AssertionError(f"no supporting items in {alt}")


def _tier(summary: Any) -> str:
    tier = _find(summary, "tier")
    if isinstance(tier, dict):
        tier = tier.get("label") or tier.get("name") or tier.get("tier")
    assert isinstance(tier, str) and tier, summary
    return tier.strip().lower()


def _alt_names(alt: Any) -> list[str]:
    if isinstance(alt, str):
        return [alt.lower()]
    names = []
    for key, value in alt.items():
        if isinstance(value, str) and any(
            p in key.lower() for p in ("name", "label", "title", "condition", "id")
        ):
            names.append(value.lower())
    assert names, alt
    return names


def test_tc277_hannah_names_osteitis_condensans_ilii_with_rheumatology_review(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    summary = _summary(client, headers, HANNAH)
    alts = _alternatives(summary)
    alt = _alt_with(alts, OCI)
    assert len(_supporting(alt)) >= 1
    workup = _text(_find(summary, "suggestedWorkup", "workup"))
    assert "rheumatology" in workup
    assert "imaging" in workup
    assert "no treatment change" in _text(summary)


def test_tc279_demo_viewer_refused_hannah_case_summary(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "demo-viewer")
    response = client.get(f"/api/patients/{HANNAH}/case-summary", headers=headers)
    assert response.status_code == 403, response.text
    text = response.text.lower()
    assert "osteitis" not in text
    assert "tier" not in text
    assert "alternative" not in text
    assert HANNAH not in text


def test_tc280_dana_names_fibromyalgia_and_tier_is_not_high(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    summary = _summary(client, headers, DANA)
    alt = _alt_with(_alternatives(summary), "fibromyalgia")
    assert len(_supporting(alt)) >= 1
    assert _tier(summary) != "high"


def test_tc282_dana_rescored_as_of_date_keeps_fibromyalgia_and_not_high(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    as_of = "2025-06-15"
    scored = client.post(
        f"/api/patients/{DANA}/score",
        headers=headers,
        json={"asOf": as_of, "asOfDate": as_of},
    )
    assert scored.status_code in (200, 201), scored.text
    assert as_of in scored.text
    assert _tier(scored.json()) != "high"

    summary = _summary(client, headers, DANA)
    alt = _alt_with(_alternatives(summary), "fibromyalgia")
    assert len(_supporting(alt)) >= 1
    assert _tier(summary) != "high"


def test_tc283_alternative_is_a_pattern_to_consider_not_a_diagnosis(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    summary = _summary(client, headers, HANNAH)
    _alt_with(_alternatives(summary), OCI)
    text = _text(summary)
    assert "consider" in text
    assert re.search(r"not (a|stated as a|an?) diagnosis|never a diagnosis|not diagnos", text)
    assert not re.search(r"hannah has osteitis", text)
    assert not re.search(r"(has|diagnosed with|diagnosis of) osteitis condensans", text)
    for word in FORBIDDEN:
        assert word not in text, word


def test_tc284_alternatives_limited_to_configured_look_alikes(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session)
    pack = client.get("/api/condition-pack/active", headers=headers)
    assert pack.status_code == 200, pack.text
    pack_text = _text(pack.json())
    for patient in (HANNAH, DANA):
        alts = _alternatives(_summary(client, headers, patient))
        for alt in alts:
            names = _alt_names(alt)
            assert any(
                n in pack_text or n.replace("pattern consistent with ", "") in pack_text
                for n in names
            ), (alt, "is not a configured look-alike")
