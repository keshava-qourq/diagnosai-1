"""AC-134, AC-135, AC-136: role guards refuse a view the role does not allow."""

import secrets
from typing import Annotated
from uuid import uuid4

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import (
    CLINICIAN_ROLE,
    DEMO_VIEWER_ROLE,
    clinician_user,
    ensure_user,
    replay_user,
)
from app.database import get_db
from app.main import app as main_app
from app.models import User

_probe = FastAPI()


@_probe.get("/clinical")
def _clinical(_: Annotated[User, Depends(clinician_user)]) -> dict[str, str]:
    return {"data": "case"}


@_probe.get("/replay")
def _replay(_: Annotated[User, Depends(replay_user)]) -> dict[str, str]:
    return {"data": "replay"}


def _headers(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:12]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200
    assert r.json()["role"] == role
    tok = r.json()["token"]
    return {"Authorization": f"Bearer {tok}"}


@pytest.fixture
def probe(db_session: Session) -> TestClient:
    def _get_db():
        yield db_session

    _probe.dependency_overrides[get_db] = _get_db
    return TestClient(_probe)


def test_ac134_clinician_reaches_clinical_views(
    client: TestClient, probe: TestClient, db_session: Session
) -> None:
    h = _headers(client, db_session, CLINICIAN_ROLE)
    assert probe.get("/clinical", headers=h).json() == {"data": "case"}


def test_ac135_demo_viewer_reaches_replay_only(
    client: TestClient, probe: TestClient, db_session: Session
) -> None:
    h = _headers(client, db_session, DEMO_VIEWER_ROLE)
    assert probe.get("/replay", headers=h).status_code == 200
    refused = probe.get("/clinical", headers=h)
    assert refused.status_code == 403
    assert "case" not in refused.text


def test_ac136_unauthenticated_direct_address_is_refused(probe: TestClient) -> None:
    r = probe.get("/clinical")
    assert r.status_code == 401
    assert "case" not in r.text


def test_ac134_me_returns_the_role(client: TestClient, db_session: Session) -> None:
    h = _headers(client, db_session, CLINICIAN_ROLE)
    r = client.get("/api/auth/me", headers=h)
    assert r.status_code == 200
    assert r.json()["role"] == CLINICIAN_ROLE
    assert main_app is not None
