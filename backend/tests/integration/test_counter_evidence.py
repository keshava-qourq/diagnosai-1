"""Counter-evidence and look-alike rules (US-015): AC-050, AC-051 and AC-052."""

import json
from typing import Any

from fastapi.testclient import TestClient

AS_OF = "2025-06-30"
HANNAH = "synth-hero-03"
DANA = "synth-hero-06"


def _score(c: TestClient, patient: str) -> Any:
    response = c.post(f"/api/patients/{patient}/score", json={"asOf": AS_OF, "asOfDate": AS_OF})
    assert response.status_code in (200, 201), response.text
    return response.json()


def _summary(c: TestClient, patient: str) -> Any:
    response = c.get(f"/api/patients/{patient}/case-summary", params={"asOf": AS_OF})
    assert response.status_code == 200, response.text
    return response.json()


def _blob(node: Any) -> str:
    return json.dumps(node).lower()


def _find(data: Any, *keys: str) -> Any:
    if isinstance(data, dict):
        for key in keys:
            if key in data:
                return data[key]
        for value in data.values():
            found = _find(value, *keys)
            if found is not None:
                return found
    elif isinstance(data, list):
        for value in data:
            found = _find(value, *keys)
            if found is not None:
                return found
    return None


def _tier(data: Any) -> str:
    return str(_find(data, "tier")).lower()


def _counter(data: Any) -> Any:
    return _find(data, "counterEvidence", "counter_evidence", "evidenceAgainst")


def _alternatives(data: Any) -> Any:
    return _find(data, "alternatives", "lookAlikes", "look_alikes")


def test_tc174_hannah_moderate_or_low_with_counter_evidence(auth_client: TestClient) -> None:
    _score(auth_client, HANNAH)
    summary = _summary(auth_client, HANNAH)
    assert _tier(summary) in ("moderate", "low")
    text = _blob(summary)
    assert "asas" in text
    assert "fired" in text
    counter = _blob(_counter(summary))
    for item in ("postpartum", "sclerosis", "erosion", "crp", "standing"):
        assert item in counter, item
    assert "pattern consistent with osteitis condensans ilii" in _blob(_alternatives(summary))
    assert "diagnosis of" not in text


def test_tc176_hannah_scored_twice_gives_same_outcome(auth_client: TestClient) -> None:
    _score(auth_client, HANNAH)
    first = _summary(auth_client, HANNAH)
    assert _tier(first) in ("moderate", "low")
    _score(auth_client, HANNAH)
    second = _summary(auth_client, HANNAH)
    assert _tier(second) == _tier(first)
    assert _counter(second) == _counter(first)
    assert _alternatives(second) == _alternatives(first)


def test_tc177_dana_moderate_at_most_with_counter_evidence(auth_client: TestClient) -> None:
    _score(auth_client, DANA)
    summary = _summary(auth_client, DANA)
    assert _tier(summary) in ("moderate", "low")
    counter = _blob(_counter(summary))
    assert "normal" in counter and "lab" in counter
    assert "nsaid" in counter
    assert "widespread" in counter


def test_tc179_dana_not_high_on_worklist(auth_client: TestClient) -> None:
    _score(auth_client, DANA)
    response = auth_client.get("/api/worklist", params={"search": "Dana", "q": "Dana"})
    assert response.status_code == 200, response.text
    body = response.json()
    rows = body if isinstance(body, list) else _find(body, "items", "patients", "rows")
    assert isinstance(rows, list)
    matches = [r for r in rows if DANA in json.dumps(r) or "dana" in json.dumps(r).lower()]
    assert len(matches) == 1, response.text
    assert _tier(matches[0]) in ("moderate", "low")


def test_tc180_summary_names_fired_rule_evidence_and_adjustment(auth_client: TestClient) -> None:
    active = auth_client.get("/api/condition-pack/active")
    assert active.status_code == 200, active.text
    version = str(active.json()["version"])
    _score(auth_client, DANA)
    summary = _summary(auth_client, DANA)
    rules = _find(
        summary, "counterEvidenceRules", "firedRules", "counterEvidence", "counter_evidence"
    )
    assert isinstance(rules, list) and rules
    for rule in rules:
        assert isinstance(rule, dict), rule
        assert _find(rule, "name", "rule", "ruleName"), rule
        assert _find(rule, "evidence", "triggers", "triggeredBy"), rule
        assert _find(rule, "tierAdjustment", "adjustment", "tier_adjustment") is not None, rule
    seen = _find(summary, "packVersion", "pack_version")
    if seen is None:
        seen = _find(summary, "pack", "version")
        if isinstance(seen, dict):
            seen = seen.get("version")
    assert str(seen) == version


def test_tc182_counter_rule_missing_tier_adjustment_rejected(auth_client: TestClient) -> None:
    before = auth_client.get("/api/condition-pack/active")
    assert before.status_code == 200, before.text
    lines = [
        "name: axSpA PoC pack",
        "version: 9.9.0",
        "code_sets:",
        "  diagnosis:",
        "    - M45.9",
        "  medication:",
        "    - NSAID",
        "signals:",
        "  inflammatory_back_pain:",
        "    weight: 10",
        "  diagnosis_match:",
        "    weight: 20",
        "counter_evidence:",
        "  - name: normal labs",
        "    evidence: normal CRP",
        "look_alikes:",
        "  - name: mechanical back pain",
        "workup:",
        "  text: Consider HLA-B27 and MRI of the sacroiliac joints",
        "tiers:",
        "  high: 60",
        "  moderate: 30",
    ]
    text = "\n".join(lines) + "\n"
    rule_line = lines.index("  - name: normal labs") + 1
    response = auth_client.post("/api/condition-pack/reload", json={"content": text, "text": text})
    assert response.status_code == 422, response.text
    body = response.text.lower()
    assert "adjust" in body, response.text
    assert str(rule_line) in body, response.text
    after = auth_client.get("/api/condition-pack/active")
    assert after.status_code == 200, after.text
    for key in ("name", "version", "checksum"):
        assert after.json()[key] == before.json()[key]
