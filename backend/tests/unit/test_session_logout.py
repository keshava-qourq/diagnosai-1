"""AC-137: signing out ends the session immediately."""

from fastapi.testclient import TestClient


def test_ac137_logout_revokes_the_session(auth_client: TestClient) -> None:
    assert auth_client.get("/api/auth/me").status_code == 200

    out = auth_client.post("/api/auth/logout")

    assert out.status_code == 200
    assert out.json()["signedOut"] is True
    assert auth_client.get("/api/auth/me").status_code == 401


def test_ac137_logout_without_a_session_is_refused(client: TestClient) -> None:
    assert client.post("/api/auth/logout").status_code == 401
