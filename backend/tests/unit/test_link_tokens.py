"""AC-140, AC-141, AC-142: link tokens are random, altered ones fail, revoked or expired ones fail."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import AccessLink, Patient
from app.services import LinkNoLongerValid, open_access_link


def _patient(db: Session) -> Patient:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"ds-{uuid4().hex}", display_name="Test One")
    db.add(p)
    db.flush()
    return p


def _issue(client: TestClient, pid: str, hours: int = 24) -> dict:
    r = client.post(f"/api/patients/{pid}/links", json={"kind": "share", "expiresInHours": hours})
    assert r.status_code == 201, r.text
    return r.json()


def test_ac140_token_is_random_and_only_its_hash_is_stored(
    auth_client: TestClient, db_session: Session
) -> None:
    p = _patient(db_session)
    a = _issue(auth_client, p.id)
    b = _issue(auth_client, p.id)
    assert a["token"] != b["token"]
    assert len(a["token"]) >= 40
    assert p.id not in a["token"] and p.dataset_patient_id not in a["token"]
    stored = db_session.get(AccessLink, a["linkId"])
    assert stored is not None and stored.token_hash != a["token"]


def test_ac140_unknown_patient_and_bad_input_are_refused(
    auth_client: TestClient, db_session: Session
) -> None:
    assert (
        auth_client.post(
            "/api/patients/nope/links", json={"kind": "share", "expiresInHours": 1}
        ).status_code
        == 404
    )
    p = _patient(db_session)
    bad = auth_client.post(f"/api/patients/{p.id}/links", json={"kind": "x", "expiresInHours": 1})
    assert bad.status_code == 422
    zero = auth_client.post(
        f"/api/patients/{p.id}/links", json={"kind": "invite", "expiresInHours": 0}
    )
    assert zero.status_code == 422


def test_ac140_issuing_needs_a_session(client: TestClient) -> None:
    r = client.post("/api/patients/x/links", json={"kind": "share", "expiresInHours": 1})
    assert r.status_code == 401


def test_ac141_a_valid_token_reaches_only_its_patient_and_an_altered_one_nothing(
    auth_client: TestClient, db_session: Session
) -> None:
    p = _patient(db_session)
    issued = _issue(auth_client, p.id)
    assert open_access_link(db_session, issued["token"]).id == p.id
    tok = issued["token"]
    altered = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    with pytest.raises(LinkNoLongerValid):
        open_access_link(db_session, altered)


def test_ac142_a_revoked_link_is_no_longer_valid(
    auth_client: TestClient, db_session: Session
) -> None:
    p = _patient(db_session)
    issued = _issue(auth_client, p.id)
    r = auth_client.delete(f"/api/links/{issued['linkId']}")
    assert r.status_code == 200 and r.json()["revoked"] is True
    with pytest.raises(LinkNoLongerValid):
        open_access_link(db_session, issued["token"])


def test_ac142_an_expired_link_is_no_longer_valid(
    auth_client: TestClient, db_session: Session
) -> None:
    p = _patient(db_session)
    issued = _issue(auth_client, p.id)
    link = db_session.get(AccessLink, issued["linkId"])
    link.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    db_session.flush()
    with pytest.raises(LinkNoLongerValid):
        open_access_link(db_session, issued["token"])


def test_ac142_revoking_an_unknown_link_is_not_found(auth_client: TestClient) -> None:
    assert auth_client.delete("/api/links/nope").status_code == 404
