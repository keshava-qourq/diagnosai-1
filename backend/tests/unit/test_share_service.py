"""AC-071, AC-073, AC-074: share link, matching QR payload, revocation."""

from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Patient


def _invite(auth_client: TestClient, db: Session) -> tuple[str, str]:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"ds-{uuid4().hex}")
    db.add(p)
    db.flush()
    body = {"kind": "invite", "expiresInHours": 2}
    tok = auth_client.post(f"/api/patients/{p.id}/links", json=body).json()["token"]
    return p.id, tok


def test_ac071_share_returns_link_and_matching_qr(
    auth_client: TestClient, db_session: Session
) -> None:
    _, tok = _invite(auth_client, db_session)
    r = auth_client.post(f"/api/portal/{tok}/share")
    assert r.status_code == 200
    data = r.json()
    assert data["token"] != tok
    assert data["token"] in data["shareLink"]
    assert data["qrPayload"] == data["shareLink"]


def test_ac071_altered_token_gets_no_share(auth_client: TestClient, db_session: Session) -> None:
    _, tok = _invite(auth_client, db_session)
    altered = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    assert auth_client.post(f"/api/portal/{altered}/share").status_code >= 400


def test_ac073_revoked_share_shows_no_data(auth_client: TestClient, db_session: Session) -> None:
    _, tok = _invite(auth_client, db_session)
    data = auth_client.post(f"/api/portal/{tok}/share").json()
    assert auth_client.get(f"/api/portal/{data['token']}/visit-prep").status_code == 200
    assert auth_client.delete(f"/api/links/{data['linkId']}").status_code == 200
    r = auth_client.get(f"/api/portal/{data['token']}/visit-prep")
    assert r.status_code >= 400
    assert "patient" not in r.text.lower() or "no longer valid" in r.text.lower()
