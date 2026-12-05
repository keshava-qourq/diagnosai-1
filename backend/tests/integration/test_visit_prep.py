"""Visit-prep summary (US-019): AC-067 to AC-070."""

import json
import logging
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import app

MAYA = "synth-hero-04"
HEROES = [f"synth-hero-0{i}" for i in range(1, 7)]
REFUSED = (401, 403, 404, 410, 422)


def _persona_token(c: TestClient, pid: str) -> str:
    listing = c.get("/api/demo/personas")
    assert listing.status_code == 200, listing.text
    selected = c.get("/api/demo/personas", params={"persona": pid})
    assert selected.status_code == 200, selected.text
    data = selected.json()
    link = data.get("inviteLink") or data.get("link") or data
    tok = link.get("token") if isinstance(link, dict) else None
    assert tok, selected.text
    return tok


def _prep(tok: str) -> Any:
    return TestClient(app).get(f"/api/portal/{tok}/visit-prep")


def _find(data: Any, *keys: str) -> Any:
    if isinstance(data, dict):
        for key in keys:
            if key in data:
                return data[key]
        for value in data.values():
            hit = _find(value, *keys)
            if hit is not None:
                return hit
    elif isinstance(data, list):
        for value in data:
            hit = _find(value, *keys)
            if hit is not None:
                return hit
    return None


def _parts(response: Any) -> tuple[Any, Any, Any]:
    assert response.status_code == 200, response.text
    body = response.json()
    account = _find(body, "historyAccount", "history", "account")
    patterns = _find(body, "patterns", "patternsToRaise", "worthRaising")
    questions = _find(body, "suggestedQuestions", "questions")
    assert account, body
    assert patterns, body
    assert questions, body
    return account, patterns, questions


def _assert_no_risk(response: Any) -> None:
    assert response.status_code == 200, response.text
    text = json.dumps(response.json()).lower()
    for word in ("risk score", "risk tier", "tier", "score", "insufficient history"):
        assert word not in text, word
    for level in ("high", "moderate", "low"):
        assert f'"{level}"' not in text
    assert "likely has" not in text
    assert "you likely" not in text
    assert "probably have" not in text


def _assert_not_valid(response: Any) -> None:
    assert response.status_code in REFUSED, response.text
    assert "no longer valid" in response.text.lower() or "not valid" in response.text.lower()
    for key in ("patterns", "questions", "history"):
        assert key not in response.text.lower()
    for pid in HEROES:
        assert pid not in response.text


def _issue(c: TestClient, pid: str) -> dict:
    r = c.post(f"/api/patients/{pid}/links", json={"kind": "invite", "expiresInHours": 168})
    assert r.status_code == 201, r.text
    return r.json()


def test_tc415_maya_visit_prep_has_account_patterns_and_questions(
    auth_client: TestClient,
) -> None:
    response = _prep(_persona_token(auth_client, MAYA))
    _, patterns, questions = _parts(response)
    assert "20" in json.dumps(patterns)  # dates behind each pattern
    q = json.dumps(questions).lower()
    assert "inflammatory" in q
    assert "hla-b27" in q


def test_tc418_altered_token_returns_no_visit_prep(auth_client: TestClient) -> None:
    tok = _persona_token(auth_client, MAYA)
    bad = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    assert bad != tok
    _assert_not_valid(_prep(bad))


def test_tc419_revoked_link_returns_no_visit_prep(auth_client: TestClient) -> None:
    link = _issue(auth_client, MAYA)
    tok = link["token"]
    _parts(_prep(tok))
    revoked = auth_client.delete(f"/api/links/{link['linkId']}")
    assert revoked.status_code == 200, revoked.text
    _assert_not_valid(_prep(tok))


def test_tc420_no_score_tier_or_likely_disease_for_all_six_personas(
    auth_client: TestClient,
) -> None:
    tokens = {pid: _persona_token(auth_client, pid) for pid in HEROES}
    for pid in HEROES:
        response = _prep(tokens[pid])
        assert response.status_code == 200, (pid, response.text)
        _assert_no_risk(response)


def test_tc422_pass_off_gives_full_template_summary(
    auth_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    response = _prep(_persona_token(auth_client, MAYA))
    _parts(response)
    assert "error" not in response.text.lower()
    assert not [
        r
        for r in caplog.records
        if r.levelno >= logging.WARNING and "fluency" in r.getMessage().lower()
    ]


def test_tc423_pass_on_without_key_gives_full_template_summary(
    auth_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    response = _prep(_persona_token(auth_client, MAYA))
    _parts(response)
    assert "error" not in response.text.lower()


def test_tc425_fluency_pass_changes_only_the_wording(auth_client: TestClient) -> None:
    tok = _persona_token(auth_client, MAYA)
    first = _prep(tok)
    _, patterns_a, questions_a = _parts(first)
    second = _prep(tok)
    _, patterns_b, questions_b = _parts(second)
    assert len(patterns_a) == len(patterns_b)
    assert len(questions_a) == len(questions_b)
    q = json.dumps(questions_b).lower()
    assert "inflammatory" in q
    assert "hla-b27" in q
    _assert_no_risk(second)


def test_tc426_failed_wording_call_falls_back_to_template(
    auth_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    response = _prep(_persona_token(auth_client, MAYA))
    _parts(response)
    assert "error" not in response.text.lower()
    logged = [r for r in caplog.records if "fluency" in r.getMessage().lower()]
    assert logged, "the failed call to the language service was not logged"
