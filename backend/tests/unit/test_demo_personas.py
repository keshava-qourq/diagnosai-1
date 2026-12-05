"""AC-055: the persona picker lists six heroes and issues a link for the selected one."""

from fastapi.testclient import TestClient


def test_ac055_lists_six_personas_without_a_link(auth_client: TestClient) -> None:
    r = auth_client.get("/api/demo/personas")
    assert r.status_code == 200
    body = r.json()
    assert [p["patientId"] for p in body["personas"]] == [f"synth-hero-0{n}" for n in range(1, 7)]
    assert body["inviteLink"] is None


def test_ac055_selected_persona_gets_a_working_link(
    auth_client: TestClient, client: TestClient
) -> None:
    r = auth_client.get("/api/demo/personas", params={"persona": "synth-hero-02"})
    assert r.status_code == 200
    tok = r.json()["inviteLink"]["token"]
    assert client.get(f"/api/portal/{tok}/health-story").status_code == 200


def test_ac055_unknown_persona_is_refused(auth_client: TestClient) -> None:
    r = auth_client.get("/api/demo/personas", params={"persona": "synth-hero-07"})
    assert r.status_code == 404 or r.status_code >= 400
    assert "inviteLink" not in r.json()
