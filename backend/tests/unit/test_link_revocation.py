"""AC-141, AC-142: a link reaches only its own patient; revoking twice is harmless."""

from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Patient
from app.services import open_access_link


def _patient(db: Session) -> Patient:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"ds-{uuid4().hex}")
    db.add(p)
    db.flush()
    return p


def test_ac141_each_link_reaches_only_its_own_patient(
    auth_client: TestClient, db_session: Session
) -> None:
    one, two = _patient(db_session), _patient(db_session)
    body = {"kind": "invite", "expiresInHours": 2}
    t1 = auth_client.post(f"/api/patients/{one.id}/links", json=body).json()["token"]
    t2 = auth_client.post(f"/api/patients/{two.id}/links", json=body).json()["token"]
    assert open_access_link(db_session, t1).id == one.id
    assert open_access_link(db_session, t2).id == two.id


def test_ac142_revoking_twice_still_succeeds(auth_client: TestClient, db_session: Session) -> None:
    p = _patient(db_session)
    body = {"kind": "invite", "expiresInHours": 2}
    lid = auth_client.post(f"/api/patients/{p.id}/links", json=body).json()["linkId"]
    assert auth_client.delete(f"/api/links/{lid}").status_code == 200
    assert auth_client.delete(f"/api/links/{lid}").status_code == 200


def test_ac142_revoking_needs_a_session(client: TestClient) -> None:
    assert client.delete("/api/links/x").status_code == 401
