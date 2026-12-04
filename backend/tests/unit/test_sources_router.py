"""Unit tests for the sources router (AC-048)."""

import secrets
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, ensure_user
from app.main import app


def test_ac048_unknown_reference_and_type_are_refused(
    client: TestClient, db_session: Session
) -> None:
    pw = secrets.token_urlsafe(16)
    email = f"c-{uuid4().hex[:10]}@example.com"
    ensure_user(db_session, email=email, password=pw, role=CLINICIAN_ROLE)
    c = TestClient(app)
    tok = c.post("/auth/login", json={"email": email, "password": pw}).json()["token"]
    c.headers["Authorization"] = f"Bearer {tok}"

    assert c.get("/api/sources/finding/nope").status_code == 404
    assert c.get("/api/sources/weird/nope").status_code == 422
