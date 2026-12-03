"""Links API and portal: unguessable, revocable invite and share links (US-039).

The portal routes (/api/portal/{token}/...) are named by the test cases but are not in the
API spec read here; they are called as the cases give them. Patient P-1001 comes from the
synthetic bundle; the second patient is the one the bundle files supply (P-2002).
"""

import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

PATIENT_A = "P-1001"
PATIENT_B = "P-2002"
REFUSED = (401, 403, 404, 410)


def _load(client: TestClient) -> None:
    for key in ("synthetic-bundle-P1001.json", "synthetic-bundle-P2002-mixed.json"):
        response = client.post("/api/ingest/bundles", json={"s3Keys": [key]})
        assert response.status_code == 200, response.text


def _issue(client: TestClient, patient_id: str, hours: int = 168) -> dict:
    response = client.post(
        f"/api/patients/{patient_id}/links",
        json={"kind": "invite", "expiresInHours": hours},
    )
    assert response.status_code == 201, response.text
    return response.json()


def _story(client: TestClient, tok: str):
    return client.get(f"/api/portal/{tok}/health-story")


def _alter_last(tok: str) -> str:
    return tok[:-1] + ("A" if tok[-1] != "A" else "B")


def _assert_no_data(response, patient_ids=(PATIENT_A, PATIENT_B)) -> None:
    assert response.status_code in REFUSED, response.text
    for pid in patient_ids:
        assert pid not in response.text


def _assert_not_valid(response) -> None:
    assert response.status_code in REFUSED, response.text
    assert "no longer valid" in response.text.lower()
    for pid in (PATIENT_A, PATIENT_B):
        assert pid not in response.text


def test_tc044_issued_link_tokens_are_random_and_unrelated_to_the_patient(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    first = _issue(auth_client, PATIENT_A)["token"]
    second = _issue(auth_client, PATIENT_A)["token"]
    third = _issue(auth_client, PATIENT_B)["token"]

    for tok, banned in (
        (first, ("P-1001", "Jane", "Doe")),
        (second, ("P-1001", "Jane", "Doe")),
        (third, ("P-2002", "Omar", "Haddad")),
    ):
        assert len(tok) >= 32
        for word in banned:
            assert word not in tok
    assert len({first, second, third}) == 3
    assert first[:8] != second[:8]
    assert first[:8] != third[:8]
    assert second[:8] != third[:8]


def test_tc046_altered_token_returns_no_patient_data(auth_client: TestClient) -> None:
    _load(auth_client)
    tok = _issue(auth_client, PATIENT_A)["token"]

    ok = _story(auth_client, tok)
    assert ok.status_code == 200, ok.text

    first_char = ("A" if tok[0] != "A" else "B") + tok[1:]
    mid = len(tok) // 2
    middle = tok[:mid] + ("A" if tok[mid] != "A" else "B") + tok[mid + 1 :]
    swapped = None
    for i, ch in enumerate(tok):
        if ch.isalpha():
            swapped = tok[:i] + ch.swapcase() + tok[i + 1 :]
            break
    assert swapped is not None
    altered = [
        first_char,
        middle,
        _alter_last(tok),
        swapped,
        tok + "x",
        tok[:-1],
    ]
    for bad in altered:
        assert bad != tok
        _assert_no_data(_story(auth_client, bad), patient_ids=(PATIENT_A, PATIENT_B))

    again = _story(auth_client, tok)
    assert again.status_code == 200, again.text


def test_tc047_altered_token_is_refused_on_every_portal_action(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    tok = _issue(auth_client, PATIENT_A)["token"]
    bad = _alter_last(tok)

    _assert_no_data(auth_client.get(f"/api/portal/{bad}/intake/next"))
    _assert_no_data(auth_client.get(f"/api/portal/{bad}/visit-prep"))
    answer = auth_client.post(
        f"/api/portal/{bad}/intake/answers",
        json={"questionId": "morning-stiffness", "answer": "Yes"},
    )
    assert answer.status_code in REFUSED + (422,), answer.text
    assert answer.status_code != 200
    share = auth_client.post(f"/api/portal/{bad}/share")
    _assert_no_data(share)
    assert (
        "token" not in share.json()
        if share.headers.get("content-type", "").startswith("application/json")
        and isinstance(share.json(), dict)
        else True
    )


def test_tc048_a_link_reaches_only_the_patient_it_was_issued_for(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    tok_a = _issue(auth_client, PATIENT_A)["token"]
    tok_b = _issue(auth_client, PATIENT_B)["token"]

    story_a = _story(auth_client, tok_a)
    story_b = _story(auth_client, tok_b)
    assert story_a.status_code == 200, story_a.text
    assert story_b.status_code == 200, story_b.text
    assert PATIENT_B not in story_a.text
    assert PATIENT_A not in story_b.text
    assert story_a.json() != story_b.json()


def test_tc049_a_valid_token_for_one_patient_never_reaches_another(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    _issue(auth_client, PATIENT_A)
    tok_b = _issue(auth_client, PATIENT_B)["token"]

    for path in ("health-story", "visit-prep", "intake/next"):
        response = auth_client.get(f"/api/portal/{tok_b}/{path}")
        assert response.status_code == 200, response.text
        assert PATIENT_A not in response.text
        assert "Jane" not in response.text


def test_tc051_revoked_link_returns_no_data_and_says_it_is_no_longer_valid(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    link = _issue(auth_client, PATIENT_A)
    tok = link["token"]

    assert _story(auth_client, tok).status_code == 200

    revoked = auth_client.delete(f"/api/links/{link['linkId']}")
    assert revoked.status_code == 200, revoked.text
    assert revoked.json()["revoked"] is True

    _assert_not_valid(_story(auth_client, tok))
    _assert_not_valid(auth_client.get(f"/api/portal/{tok}/visit-prep"))


def _expire_all_links(db_session: Session) -> None:
    """Move the expiry of every stored link into the past (the test's clock jump)."""
    bind = db_session.get_bind()
    inspector = inspect(bind)
    moved = 0
    for table in inspector.get_table_names():
        columns = [c["name"] for c in inspector.get_columns(table)]
        expiry = [c for c in columns if "expir" in c.lower()]
        if expiry and "link" in table.lower():
            db_session.execute(
                text(f'UPDATE "{table}" SET "{expiry[0]}" = now() - interval \'1 hour\'')
            )
            moved += 1
    assert moved == 1


def test_tc052_expired_link_returns_no_data_and_says_it_is_no_longer_valid(
    auth_client: TestClient, db_session: Session
) -> None:
    _load(auth_client)
    tok = _issue(auth_client, PATIENT_A, hours=1)["token"]

    assert _story(auth_client, tok).status_code == 200

    _expire_all_links(db_session)

    _assert_not_valid(_story(auth_client, tok))


def test_tc053_revoking_without_signing_in_is_refused(
    auth_client: TestClient, client: TestClient
) -> None:
    _load(auth_client)
    link = _issue(auth_client, PATIENT_A)

    anonymous = TestClient(client.app)
    response = anonymous.delete(f"/api/links/{link['linkId']}")
    assert response.status_code == 401

    still = _story(auth_client, link["token"])
    assert still.status_code == 200, still.text


def test_tc054_revoking_a_link_that_does_not_exist_is_refused(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    link = _issue(auth_client, PATIENT_A)

    response = auth_client.delete("/api/links/not-a-real-link-0000")
    assert response.status_code == 404

    still = _story(auth_client, link["token"])
    assert still.status_code == 200, still.text


def test_tc058_link_reached_health_story_carries_the_synthetic_data_label(
    auth_client: TestClient,
) -> None:
    _load(auth_client)
    tok = _issue(auth_client, PATIENT_A)["token"]

    response = _story(auth_client, tok)
    assert response.status_code == 200, response.text
    body = json.dumps(response.json()).lower()
    assert "synthetic" in body
    assert "demonstration" in body or "demo" in body


@pytest.fixture(autouse=True)
def _clean_overrides():
    yield
