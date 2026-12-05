"""Portal health story (US-017): AC-057 to AC-060."""

import json
from datetime import UTC, date, datetime
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models import ClaimLine, FhirResource, Patient

MARCUS = "synth-hero-01"
PRIYA = "synth-hero-02"
HANNAH = "synth-hero-03"
LUIS = "synth-hero-05"
TAGS = {"Record", "Insurance claim", "You told us"}
GAP_TEXT = "could not reach records for this period"


def _persona_token(c: TestClient, pid: str) -> str:
    r = c.get("/api/demo/personas", params={"persona": pid})
    assert r.status_code == 200, r.text
    data = r.json()
    link = data.get("inviteLink") or data.get("link") or data
    tok = link.get("token") if isinstance(link, dict) else None
    assert tok, r.text
    return tok


def _story(tok: str) -> Any:
    return TestClient(app).get(f"/api/portal/{tok}/health-story")


def _ok_story(c: TestClient, pid: str) -> dict[str, Any]:
    r = _story(_persona_token(c, pid))
    assert r.status_code == 200, r.text
    return r.json()


def _tags(item: dict[str, Any]) -> list[str]:
    tags = item.get("sourceTags")
    if tags is None:
        tags = [item.get("sourceTag")]
    return tags if isinstance(tags, list) else [tags]


def _dated_items(body: dict[str, Any]) -> list[dict[str, Any]]:
    return [i for i in body["items"] if i.get("date") and any(_tags(i))]


def test_tc348_priya_story_in_date_order_with_source_tags(auth_client: TestClient) -> None:
    body = _ok_story(auth_client, PRIYA)
    items = _dated_items(body)
    assert items
    dates = [i["date"][:10] for i in items]
    assert dates == sorted(dates)
    seen: set[str] = set()
    for item in items:
        assert item["description"]
        tags = _tags(item)
        assert tags
        for t in tags:
            assert t in TAGS, item
        seen.update(tags)
    assert seen == TAGS


def test_tc350_changed_token_returns_no_story(auth_client: TestClient) -> None:
    tok = _persona_token(auth_client, PRIYA)
    bad = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    assert bad != tok
    r = _story(bad)
    assert r.status_code in (401, 403, 404, 410, 422), r.text
    assert "items" not in r.text
    assert PRIYA not in r.text


def test_tc351_luis_unreachable_early_history_is_a_gap(auth_client: TestClient) -> None:
    body = _ok_story(auth_client, LUIS)
    text = json.dumps(body).lower()
    assert GAP_TEXT in text


def test_tc353_gap_over_twelve_months_is_worded(
    auth_client: TestClient, db_session: Session
) -> None:
    pid = "synth-test-07"
    if db_session.get(Patient, pid) is None:
        db_session.add(Patient(id=pid, dataset_patient_id=pid))
        db_session.flush()
    loaded = datetime(2026, 1, 1, tzinfo=UTC)
    for day in (date(2021, 1, 12), date(2021, 3, 3)):
        db_session.add(
            FhirResource(
                id=str(uuid4()),
                patient_id=pid,
                resource_type="Observation",
                resource_fhir_id=uuid4().hex,
                effective_date=day,
                resource={"code": {"text": "CRP"}},
                source_file="bundle-nadia-S07.json",
                loaded_at=loaded,
            )
        )
    db_session.add(
        ClaimLine(
            id=str(uuid4()),
            patient_id=pid,
            service_date=date(2022, 5, 20),
            diagnosis_codes=["M54.5"],
            procedure_codes=["98940"],
            provider="Other clinic",
            source_file="claims-nadia-S07.csv",
            loaded_at=loaded,
        )
    )
    db_session.flush()
    r = auth_client.post(
        f"/api/patients/{pid}/links", json={"kind": "invite", "expiresInHours": 168}
    )
    assert r.status_code == 201, r.text
    resp = _story(r.json()["token"])
    assert resp.status_code == 200, resp.text
    assert GAP_TEXT in json.dumps(resp.json()).lower()


def _assert_no_risk(body: dict[str, Any], extra: tuple[str, ...] = ()) -> None:
    text = json.dumps(body).lower()
    for word in ("risk score", "risk tier", "tier", "score", "spondyloarthritis", *extra):
        assert word not in text, word
    for level in ("high", "moderate", "low"):
        assert f'"{level}"' not in text


def test_tc354_marcus_story_has_no_tier_score_or_disease(auth_client: TestClient) -> None:
    _assert_no_risk(_ok_story(auth_client, MARCUS))


def test_tc355_hannah_story_names_no_condition(auth_client: TestClient) -> None:
    _assert_no_risk(_ok_story(auth_client, HANNAH), ("osteitis condensans",))


def _summaries(body: dict[str, Any]) -> list[dict[str, Any]]:
    found = []
    for key, value in body.items():
        if "summar" in key.lower() and isinstance(value, list):
            found.extend(v for v in value if isinstance(v, dict))
    return found


def test_tc357_back_pain_summary_line_lists_its_dated_items(auth_client: TestClient) -> None:
    body = _ok_story(auth_client, MARCUS)
    lines = [
        s
        for s in _summaries(body)
        if "back" in json.dumps(s).lower() and "pain" in json.dumps(s).lower()
    ]
    assert lines, body.keys()
    line = lines[0]
    assert "6" in json.dumps({k: v for k, v in line.items() if isinstance(v, str)})
    children = next(v for v in line.values() if isinstance(v, list))
    assert len(children) == 6
    for child in children:
        assert child["date"]
        assert child["description"]
        assert any(_tags(child))
