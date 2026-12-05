"""AC-067, AC-068, AC-069: the visit-prep endpoint."""

import re

import pytest
from fastapi.testclient import TestClient

PERSONAS = [f"synth-hero-0{n}" for n in range(1, 7)]


def _token(auth_client: TestClient, pid: str) -> str:
    r = auth_client.post(
        f"/api/patients/{pid}/links", json={"kind": "invite", "expiresInHours": 24}
    )
    assert r.status_code == 201, r.text
    return r.json()["token"]


def test_ac067_summary_has_all_three_parts(auth_client: TestClient, client: TestClient) -> None:
    tok = _token(auth_client, "synth-hero-04")
    r = client.get(f"/api/portal/{tok}/visit-prep")
    assert r.status_code == 200
    body = r.json()
    assert body["historyAccount"] and body["patterns"]
    texts = [q["text"] for q in body["questions"]]
    assert any("inflammatory back pain" in t for t in texts)
    assert any("HLA-B27" in t for t in texts)


def test_ac067_altered_token_returns_nothing(auth_client: TestClient, client: TestClient) -> None:
    tok = _token(auth_client, "synth-hero-04")
    altered = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    r = client.get(f"/api/portal/{altered}/visit-prep")
    assert r.status_code >= 400
    assert "patterns" not in r.json()


@pytest.mark.parametrize("pid", PERSONAS)
def test_ac068_no_score_or_tier(auth_client: TestClient, client: TestClient, pid: str) -> None:
    tok = _token(auth_client, pid)
    r = client.get(f"/api/portal/{tok}/visit-prep")
    assert r.status_code == 200
    body = r.json()
    assert not re.search(r"\b(score|tier|insufficient history)\b", r.text, re.IGNORECASE)
    assert not re.search(r"likely (has|have)", r.text, re.IGNORECASE)
    assert body["historyAccount"] and body["patterns"] and body["questions"]


def test_ac069_fluency_on_without_key_gives_template(
    auth_client: TestClient, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    tok = _token(auth_client, "synth-hero-04")
    base = client.get(f"/api/portal/{tok}/visit-prep").json()
    monkeypatch.setenv("VISIT_PREP_FLUENCY_ENABLED", "true")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = client.get(f"/api/portal/{tok}/visit-prep")
    assert r.status_code == 200
    assert r.json() == base
