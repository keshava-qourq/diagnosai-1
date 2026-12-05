"""AC-114, AC-115, AC-116: the plain update after a negative workup."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, ensure_user
from app.workup_update_service import build_update

BANNED = (
    "high",
    "moderate",
    "low",
    "risk",
    "score",
    "tier",
    "spondyl",
    "axspa",
    "likely has",
    "probably has",
    "insufficient history",
)


def test_ac114_update_names_tests_and_next_steps() -> None:
    u = build_update("negative", "negative", "negative", None)
    assert len(u.tests_done) == 3 and len(u.ruled_out) == 3
    assert "CRP" in u.tests_done[0] and "HLA-B27" in u.tests_done[1]
    assert "contact your care team" in u.if_symptoms_change


def test_ac115_update_has_no_score_tier_or_disease() -> None:
    u = build_update("negative", "negative", "negative", None)
    text = u.model_dump_json().lower()
    assert not [w for w in BANNED if w in text]


def test_ac114_portal_shows_update_after_outcome(client: TestClient, db_session: Session) -> None:
    pw = secrets.token_urlsafe(16)
    email = f"u-{uuid4().hex[:10]}@example.com"
    ensure_user(db_session, email=email, password=pw, role=CLINICIAN_ROLE)
    session_tok = client.post("/api/auth/login", json={"email": email, "password": pw}).json()[
        "token"
    ]
    client.headers["Authorization"] = f"Bearer {session_tok}"
    auth_client = client
    tok = auth_client.post(
        "/api/patients/synth-hero-02/links", json={"kind": "invite", "expiresInHours": 24}
    ).json()["token"]
    before = client.get(f"/api/portal/{tok}/health-story").json()
    assert before["workupUpdate"] is None
    r = auth_client.post(
        "/api/patients/synth-hero-02/outcomes",
        json={"hlaB27Result": "negative", "crpResult": "negative", "siJointMriResult": "negative"},
    )
    assert r.status_code in (200, 201), r.text
    after = client.get(f"/api/portal/{tok}/health-story").json()
    assert after["workupUpdate"]["testsDone"]
    assert not [w for w in BANNED if w in str(after["workupUpdate"]).lower()]


def test_ac116_no_notification_module_used() -> None:
    import app.workup_update_service as svc

    source = open(svc.__file__).read().lower()
    assert "smtp" not in source and "sms" not in source and "push" not in source.split('"""')[2]
