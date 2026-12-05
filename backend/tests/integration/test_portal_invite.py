"""Invite links, demo personas and the portal health story (US-016)."""

import json

from fastapi.testclient import TestClient

MAYA = "synth-hero-04"
MARCUS = "synth-hero-01"
PRIYA = "synth-hero-02"
LUIS = "synth-hero-05"
HEROES = [f"synth-hero-0{i}" for i in range(1, 7)]
REFUSED = (401, 403, 404, 410, 422)


def _issue(client: TestClient, patient_id: str) -> dict:
    response = client.post(
        f"/api/patients/{patient_id}/links",
        json={"kind": "invite", "expiresInHours": 720},
    )
    assert response.status_code == 201, response.text
    return response.json()


def _story(tok: str) -> object:
    """The story request carries no sign-in token: a fresh, anonymous client."""
    from app.main import app

    return TestClient(app).get(f"/api/portal/{tok}/health-story")


def _assert_not_valid(response) -> None:
    assert response.status_code in REFUSED, response.text
    assert "no longer valid" in response.text.lower()
    for pid in HEROES:
        assert pid not in response.text


def _assert_story_without_risk(response) -> None:
    assert response.status_code == 200, response.text
    body = json.dumps(response.json()).lower()
    assert "synthetic" in body
    assert "risk score" not in body
    assert "tier" not in body


def test_tc371_valid_invite_link_returns_story_with_no_sign_in(
    auth_client: TestClient,
) -> None:
    link = _issue(auth_client, MAYA)
    assert link["token"]
    response = _story(link["token"])
    _assert_story_without_risk(response)
    again = _story(link["token"])
    assert again.status_code == 200, again.text


def test_tc374_altered_invite_token_returns_no_patient_data(
    auth_client: TestClient,
) -> None:
    tok = _issue(auth_client, MAYA)["token"]
    bad = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    assert bad != tok
    _assert_not_valid(_story(bad))
    assert _story(tok).status_code == 200


def test_tc375_revoked_invite_link_returns_no_patient_data(
    auth_client: TestClient,
) -> None:
    link = _issue(auth_client, MAYA)
    tok = link["token"]
    assert _story(tok).status_code == 200
    revoked = auth_client.delete(f"/api/links/{link['linkId']}")
    assert revoked.status_code == 200, revoked.text
    _assert_not_valid(_story(tok))


def test_tc376_expired_invite_link_returns_no_patient_data() -> None:
    response = _story("EXP-LINK-01")
    _assert_not_valid(response)
    assert LUIS not in response.text


def test_tc380_persona_list_shows_six_heroes_and_a_valid_link_is_produced(
    auth_client: TestClient,
) -> None:
    listing = auth_client.get("/api/demo/personas")
    assert listing.status_code == 200, listing.text
    text = listing.text
    for pid in HEROES:
        assert pid in text
    body = listing.json()
    personas = body if isinstance(body, list) else body.get("personas", [])
    assert len(personas) == 6
    assert "token" not in text.lower()

    selected = auth_client.get("/api/demo/personas", params={"persona": PRIYA})
    assert selected.status_code == 200, selected.text
    data = selected.json()
    link = data.get("inviteLink") or data.get("link") or data
    tok = link.get("token") if isinstance(link, dict) else None
    assert tok
    _assert_story_without_risk(_story(tok))


def test_tc381_unknown_persona_selection_produces_no_link(
    auth_client: TestClient,
) -> None:
    response = auth_client.get("/api/demo/personas", params={"persona": "synth-hero-07"})
    assert response.status_code in (400, 404, 422), response.text
    assert "token" not in response.text.lower() or "synth-hero-07" in response.text


def test_tc384_invite_link_shows_only_the_patient_it_was_issued_for(
    auth_client: TestClient,
) -> None:
    maya = _issue(auth_client, MAYA)["token"]
    marcus = _issue(auth_client, MARCUS)["token"]
    story_maya = _story(maya)
    story_marcus = _story(marcus)
    assert story_maya.status_code == 200, story_maya.text
    assert story_marcus.status_code == 200, story_marcus.text
    assert "chiropract" in story_maya.text.lower()
    assert MARCUS not in story_maya.text
    assert MAYA not in story_marcus.text
    assert story_maya.json() != story_marcus.json()
    assert _story(maya).status_code == 200
    assert _story(marcus).status_code == 200


def test_tc385_invite_token_cannot_open_another_patients_clinician_data(
    auth_client: TestClient,
) -> None:
    tok = _issue(auth_client, MAYA)["token"]
    from app.main import app

    anonymous = TestClient(app)
    anonymous.headers["Authorization"] = f"Bearer {tok}"
    for path in ("timeline", "case-summary"):
        response = anonymous.get(f"/api/patients/{MARCUS}/{path}")
        assert response.status_code in (401, 403), response.text
        assert MARCUS not in response.text
