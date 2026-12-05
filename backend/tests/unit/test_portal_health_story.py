"""AC-053, AC-054, AC-056: the portal health story opens by invite token only."""

from fastapi.testclient import TestClient


def _issue(client: TestClient, pid: str) -> dict:
    r = client.post(f"/api/patients/{pid}/links", json={"kind": "invite", "expiresInHours": 24})
    assert r.status_code == 201, r.text
    return r.json()


def test_ac053_story_opens_without_sign_in(auth_client: TestClient, client: TestClient) -> None:
    tok = _issue(auth_client, "synth-hero-04")["token"]
    r = client.get(f"/api/portal/{tok}/health-story")
    assert r.status_code == 200
    body = r.json()
    assert body["label"] and body["items"]
    assert all(i["sourceTags"] for i in body["items"])
    text = r.text.lower()
    assert "tier" not in text and "score" not in text


def test_ac054_altered_token_returns_nothing(auth_client: TestClient, client: TestClient) -> None:
    tok = _issue(auth_client, "synth-hero-04")["token"]
    altered = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    r = client.get(f"/api/portal/{altered}/health-story")
    assert r.status_code == 410 or r.status_code >= 400
    assert "items" not in r.json()


def test_ac056_each_link_shows_only_its_patient(
    auth_client: TestClient, client: TestClient
) -> None:
    maya = _issue(auth_client, "synth-hero-04")["token"]
    marcus = _issue(auth_client, "synth-hero-01")["token"]
    a = client.get(f"/api/portal/{maya}/health-story").json()
    b = client.get(f"/api/portal/{marcus}/health-story").json()
    assert {i["id"] for i in a["items"]}.isdisjoint({i["id"] for i in b["items"]})
    assert any("chiropractic" in i["description"].lower() for i in a["items"])
