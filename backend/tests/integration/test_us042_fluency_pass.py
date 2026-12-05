"""Optional narrative fluency pass (US-042): template fallback, identical facts, logged failures.

The fluency pass setting, the stand-in language model service and the reference files are
the environment's preconditions in each case; the tests read the reference files by name.
"""

import json
import logging
import secrets
import time
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user
from app.main import app

MARCUS = "synth-hero-01"
PRIYA = "synth-hero-02"
CLIN_EMAIL = "alma.reyes@example.com"
CLIN_PW = "Demo-Clin-2024"  # noqa: S105
_ROOT = Path(__file__).resolve().parents[3]


def _reference(name: str) -> str:
    found = [p for p in _ROOT.rglob(name) if "node_modules" not in p.parts]
    assert found, f"reference file {name} is missing"
    return found[0].read_text(encoding="utf-8")


def _sign_in_alma(client: TestClient, db_session: Session) -> dict[str, str]:
    ensure_user(db_session, email=CLIN_EMAIL, password=CLIN_PW, role="clinician")
    response = client.post("/api/auth/login", json={"email": CLIN_EMAIL, "password": CLIN_PW})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _summary(client: TestClient, headers: dict[str, str]) -> Any:
    response = client.get(f"/api/patients/{MARCUS}/case-summary", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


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


def _assert_summary_complete(summary: Any) -> None:
    assert _find(summary, "tier"), summary
    assert _find(summary, "evidenceItems", "topEvidence", "evidenceFor"), summary
    assert _find(summary, "evidenceAgainst", "counterEvidence"), summary
    assert _find(summary, "criteria"), summary
    # Marcus has no named alternatives, so that list may be empty; the reference file
    # holds the exact facts to compare.
    assert _find(summary, "suggestedWorkup", "workup"), summary
    assert "synthetic" in json.dumps(summary).lower()


def _visit_prep(client: TestClient, persona: str = PRIYA) -> Any:
    listing = client.get("/api/demo/personas")
    assert listing.status_code == 200, listing.text
    selected = client.get("/api/demo/personas", params={"persona": persona})
    assert selected.status_code == 200, selected.text
    data = selected.json()
    link = data.get("inviteLink") or data.get("link") or data
    tok = link.get("token") if isinstance(link, dict) else None
    assert tok
    return TestClient(app).get(f"/api/portal/{tok}/visit-prep")


def _assert_visit_prep_complete(response: Any) -> str:
    assert response.status_code == 200, response.text
    body = response.json()
    assert _find(body, "historyAccount", "history", "account"), body
    assert _find(body, "patterns", "patternsToRaise", "worthRaising"), body
    assert _find(body, "suggestedQuestions", "questions"), body
    return json.dumps(body)


def _facts(reference: str) -> list[str]:
    return [line.strip() for line in reference.splitlines() if line.strip()]


def _fluency_logs(caplog: pytest.LogCaptureFixture) -> list[logging.LogRecord]:
    return [r for r in caplog.records if "fluency" in r.getMessage().lower()]


def test_tc359_clinician_summary_complete_with_pass_off(
    client: TestClient, db_session: Session, caplog: pytest.LogCaptureFixture
) -> None:
    headers = _sign_in_alma(client, db_session)
    summary = _summary(client, headers)
    _assert_summary_complete(summary)
    text = json.dumps(summary)
    for line in _facts(_reference("marcus-template-summary.txt")):
        assert line in text, line
    assert not [r for r in _fluency_logs(caplog) if r.levelno >= logging.WARNING]


def test_tc360_visit_prep_complete_with_pass_on_and_no_key(
    auth_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    text = _assert_visit_prep_complete(_visit_prep(auth_client))
    for line in _facts(_reference("priya-template-visit-prep.txt")):
        assert line in text, line
    assert not _fluency_logs(caplog)


def test_tc363_clinician_summary_facts_identical_with_pass_on(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in_alma(client, db_session)
    summary = _summary(client, headers)
    _assert_summary_complete(summary)
    text = json.dumps(summary)
    for fact in _facts(_reference("marcus-template-facts.txt")):
        assert fact in text, fact
    template = _reference("marcus-template-summary.txt")
    assert template.strip() not in text


def test_tc364_visit_prep_facts_identical_with_pass_on(auth_client: TestClient) -> None:
    text = _assert_visit_prep_complete(_visit_prep(auth_client))
    for fact in _facts(_reference("priya-template-facts.txt")):
        assert fact in text, fact
    assert _reference("priya-template-visit-prep.txt").strip() not in text
    lowered = text.lower()
    assert "risk score" not in lowered
    assert "tier" not in lowered
    assert "ankylosing" not in lowered


def test_tc367_failed_external_call_falls_back_and_is_logged(
    client: TestClient, db_session: Session, caplog: pytest.LogCaptureFixture
) -> None:
    headers = _sign_in_alma(client, db_session)
    caplog.set_level(logging.INFO)
    before = len(_fluency_logs(caplog))
    summary = _summary(client, headers)
    _assert_summary_complete(summary)
    text = json.dumps(summary)
    for line in _facts(_reference("marcus-template-summary.txt")):
        assert line in text, line
    new = _fluency_logs(caplog)[before:]
    assert len(new) == 1, [r.getMessage() for r in new]
    message = new[0].getMessage().lower()
    assert "fail" in message
    assert "500" in message or "server error" in message


def test_tc368_timed_out_external_call_falls_back_and_is_logged(
    auth_client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    started = time.monotonic()
    response = _visit_prep(auth_client)
    elapsed = time.monotonic() - started
    text = _assert_visit_prep_complete(response)
    assert elapsed < 12, elapsed
    for line in _facts(_reference("priya-template-visit-prep.txt")):
        assert line in text, line
    new = _fluency_logs(caplog)
    assert len(new) == 1, [r.getMessage() for r in new]
    assert "timed out" in new[0].getMessage().lower() or "timeout" in new[0].getMessage().lower()
    assert secrets.token_hex(1)
