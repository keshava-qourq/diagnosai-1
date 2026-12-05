"""Symptom intake (US-018): GET/POST /api/portal/{token}/intake/*."""

import json
import time
from datetime import date
from typing import Any

from fastapi.testclient import TestClient

MAYA = "synth-hero-04"
PRIYA = "synth-hero-02"
HEROES = [f"synth-hero-0{i}" for i in range(1, 7)]
REFUSED = (401, 403, 404, 410, 422)
TODAY = date.today().isoformat()

PRIYA_FULL = {
    "stiff": "60",
    "night": "yes",
    "exercise": "exercise",
    "buttock": "yes",
    "nsaid": "relief",
    "family": "mother",
    "body": ["lower back", "left buttock"],
}


def _issue(c: TestClient, patient_id: str) -> dict:
    response = c.post(
        f"/api/patients/{patient_id}/links",
        json={"kind": "invite", "expiresInHours": 720},
    )
    assert response.status_code == 201, response.text
    return response.json()


def _portal() -> TestClient:
    from app.main import app

    return TestClient(app)


def _next(tok: str) -> Any:
    return _portal().get(f"/api/portal/{tok}/intake/next")


def _next_ok(tok: str) -> dict:
    response = _next(tok)
    assert response.status_code == 200, response.text
    return response.json()


def _topic(question: dict) -> str:
    if question["answerType"] == "body_map":
        return "body"
    text = (question["questionId"] + " " + question["text"]).lower()
    for word, topic in (
        ("buttock", "buttock"),
        ("nsaid", "nsaid"),
        ("family", "family"),
        ("night", "night"),
        ("stiff", "stiff"),
        ("exercise", "exercise"),
        ("body", "body"),
    ):
        if word in text:
            return topic
    return "other"


def _payload(question: dict, topic: str, want: Any) -> dict:
    qid = question["questionId"]
    if topic == "body":
        return {"questionId": qid, "bodyMapAreas": want}
    options = question.get("options") or []
    if options:
        wanted = str(want).lower()
        for opt in options:
            if wanted in opt.lower():
                return {"questionId": qid, "answer": opt}
        return {"questionId": qid, "answer": options[0]}
    if topic == "stiff":
        return {"questionId": qid, "answer": f"{want} minutes"}
    if topic == "family":
        return {"questionId": qid, "answer": "Yes, mother has psoriasis"}
    if topic in ("night", "buttock"):
        return {"questionId": qid, "answer": "Yes" if want == "yes" else "No"}
    return {"questionId": qid, "answer": str(want)}


def _answer_next(tok: str, plan: dict, unknown_topics: tuple = ()) -> dict:
    """Answer the question the intake serves now; return the POST response body."""
    question = _next_ok(tok)["question"]
    assert question is not None
    topic = _topic(question)
    if topic in unknown_topics:
        body = {"questionId": question["questionId"], "unknown": True}
    else:
        body = _payload(question, topic, plan[topic])
    response = _portal().post(f"/api/portal/{tok}/intake/answers", json=body)
    assert response.status_code in (200, 201), response.text
    data = response.json()
    assert data["saved"] is True
    return data


def _complete(tok: str, plan: dict, unknown_topics: tuple = ()) -> None:
    last: dict = {}
    for _ in range(7):
        last = _answer_next(tok, plan, unknown_topics)
    assert last["done"] is True
    nxt = _next_ok(tok)
    assert nxt["done"] is True
    assert nxt["question"] is None


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _score_and_summary(c: TestClient, patient: str) -> Any:
    scored = c.post(f"/api/patients/{patient}/score", json={"asOf": TODAY, "asOfDate": TODAY})
    assert scored.status_code in (200, 201), scored.text
    assert "tier" in json.dumps(scored.json()).lower()
    summary = c.get(f"/api/patients/{patient}/case-summary", params={"asOf": TODAY})
    assert summary.status_code == 200, summary.text
    return summary.json()


def test_tc388_intake_serves_one_question_at_a_time_with_progress(
    auth_client: TestClient,
) -> None:
    tok = _issue(auth_client, PRIYA)["token"]
    first = _next_ok(tok)
    q1 = first["question"]
    assert q1 is not None and q1["whyWeAsk"].strip()
    assert first["done"] is False
    p1 = first["progress"]
    assert p1["position"] == 1
    assert p1["answered"] == 0
    assert p1["remaining"] >= 1
    assert p1["answered"] + p1["remaining"] == p1["total"]

    posted = _portal().post(
        f"/api/portal/{tok}/intake/answers",
        json={"questionId": q1["questionId"], "answer": "45 minutes"},
    )
    assert posted.status_code in (200, 201), posted.text
    assert posted.json()["saved"] is True

    second = _next_ok(tok)
    q2 = second["question"]
    assert q2 is not None
    assert q2["questionId"] != q1["questionId"]
    assert q2["whyWeAsk"].strip()
    p2 = second["progress"]
    assert p2["answered"] == p1["answered"] + 1
    assert p2["remaining"] == p1["remaining"] - 1
    assert p2["position"] == 2
    assert second["done"] is False


def test_tc390_altered_invite_token_returns_no_question(auth_client: TestClient) -> None:
    tok = _issue(auth_client, PRIYA)["token"]
    bad = tok[:-1] + ("A" if tok[-1] != "A" else "B")
    assert bad != tok
    response = _next(bad)
    assert response.status_code in REFUSED, response.text
    assert "no longer valid" in response.text.lower() or "not valid" in response.text.lower()
    assert "question" not in response.json() or response.json().get("question") is None
    for pid in HEROES:
        assert pid not in response.text


def test_tc392_completing_the_question_set_collects_every_answer(
    auth_client: TestClient,
) -> None:
    tok = _issue(auth_client, PRIYA)["token"]
    topics = []
    for _ in range(7):
        question = _next_ok(tok)["question"]
        topics.append(_topic(question))
        _answer_next(tok, PRIYA_FULL)
    assert set(topics) == {"stiff", "night", "exercise", "buttock", "nsaid", "family", "body"}
    final = _next_ok(tok)
    assert final["done"] is True
    assert final["question"] is None
    assert final["progress"]["remaining"] == 0
    assert final["progress"]["answered"] == 7


def test_tc394_saving_an_answer_with_no_value_is_refused(auth_client: TestClient) -> None:
    tok = _issue(auth_client, PRIYA)["token"]
    first = _next_ok(tok)
    qid = first["question"]["questionId"]
    for body in (
        {"questionId": qid},
        {"questionId": qid, "answer": ""},
        {"questionId": qid, "answer": None},
    ):
        response = _portal().post(f"/api/portal/{tok}/intake/answers", json=body)
        assert response.status_code in (400, 422), response.text
        assert "answer" in response.text.lower()
    again = _next_ok(tok)
    assert again["question"]["questionId"] == qid
    assert again["progress"] == first["progress"]
    assert again["progress"]["answered"] == 0


def test_tc395_full_intake_finishes_within_ten_minutes(auth_client: TestClient) -> None:
    tok = _issue(auth_client, PRIYA)["token"]
    started = time.monotonic()
    _next_ok(tok)
    for _ in range(7):
        time.sleep(20)
        _answer_next(tok, PRIYA_FULL)
    final = _next_ok(tok)
    elapsed = time.monotonic() - started
    assert final["done"] is True
    assert final["question"] is None
    assert elapsed < 600


def test_tc397_reopening_the_link_resumes_at_next_unanswered_question(
    auth_client: TestClient,
) -> None:
    tok = _issue(auth_client, MAYA)["token"]
    plan = {
        "stiff": "30",
        "night": "no",
        "exercise": "exercise",
        "buttock": "no",
        "nsaid": "relief",
        "family": "none",
        "body": ["lower back"],
    }
    served = []
    for _ in range(3):
        served.append(_next_ok(tok)["question"]["questionId"])
        _answer_next(tok, plan)
    reopened = _next_ok(tok)
    assert reopened["done"] is False
    assert reopened["question"]["questionId"] not in served
    assert reopened["progress"]["answered"] == 3
    assert reopened["progress"]["position"] == 4
    # a second, fresh session sees the same question
    assert _next_ok(tok)["question"]["questionId"] == reopened["question"]["questionId"]


def test_tc399_revoked_invite_link_does_not_resume_the_intake(
    auth_client: TestClient,
) -> None:
    link = _issue(auth_client, MAYA)
    tok = link["token"]
    plan = {"stiff": "30", "night": "no", "exercise": "exercise"}
    for _ in range(3):
        _answer_next(tok, plan)
    revoked = auth_client.delete(f"/api/links/{link['linkId']}")
    assert revoked.status_code == 200, revoked.text
    response = _next(tok)
    assert response.status_code in REFUSED, response.text
    assert "no longer valid" in response.text.lower()
    assert "whyWeAsk" not in response.text
    for pid in HEROES:
        assert pid not in response.text


def test_tc400_not_sure_is_saved_as_unknown_and_intake_continues(
    auth_client: TestClient,
) -> None:
    tok = _issue(auth_client, PRIYA)["token"]
    before = _next_ok(tok)
    for _ in range(7):
        if _topic(before["question"]) == "buttock":
            break
        _answer_next(tok, PRIYA_FULL)
        before = _next_ok(tok)
    qb = before["question"]
    assert _topic(qb) == "buttock"
    posted = _portal().post(
        f"/api/portal/{tok}/intake/answers",
        json={"questionId": qb["questionId"], "unknown": True},
    )
    assert posted.status_code in (200, 201), posted.text
    assert posted.json()["saved"] is True
    assert posted.json()["unknown"] is True
    after = _next_ok(tok)
    if after["question"] is not None:
        assert after["question"]["questionId"] != qb["questionId"]
    assert after["progress"]["answered"] == before["progress"]["answered"] + 1
    while not _next_ok(tok)["done"]:
        _answer_next(tok, PRIYA_FULL)

    summary = _score_and_summary(auth_client, PRIYA)
    entries = [
        n
        for n in _walk(summary)
        if isinstance(n, dict)
        and "status" in n
        and "buttock"
        in " ".join(str(v) for v in n.values() if not isinstance(v, (dict, list))).lower()
    ]
    assert entries, "no criteria entry for alternating buttock pain"
    for entry in entries:
        assert str(entry["status"]).lower().replace(" ", "_") == "unknown", entry
    for n in _walk(summary):
        if isinstance(n, dict):
            for k, v in n.items():
                if "against" in str(k).lower():
                    assert "buttock" not in json.dumps(v).lower()


def test_tc403_completed_intake_shows_as_you_told_us_evidence(
    auth_client: TestClient,
) -> None:
    tok = _issue(auth_client, PRIYA)["token"]
    _complete(tok, PRIYA_FULL)
    summary = _score_and_summary(auth_client, PRIYA)
    assert "you told us" in json.dumps(summary).lower()
    intake_items = [
        n
        for n in _walk(summary)
        if isinstance(n, dict) and n.get("sourceType") == "intake" and n.get("sourceRefId")
    ]
    assert intake_items, "no intake evidence in the case summary"
    night = [i for i in intake_items if "night" in json.dumps(i).lower()]
    assert night, "no night pain intake evidence"
    item = night[0]
    source = auth_client.get(f"/api/sources/intake/{item['sourceRefId']}")
    assert source.status_code == 200, source.text
    detail = source.json()
    assert detail["sourceType"] == "intake"
    assert "night" in (detail["question"] or "").lower()
    assert "yes" in (detail["answer"] or "").lower()
    assert detail["date"]


def test_tc405_no_intake_evidence_when_the_intake_is_not_done(
    auth_client: TestClient,
) -> None:
    summary = _score_and_summary(auth_client, MAYA)
    intake_items = [
        n for n in _walk(summary) if isinstance(n, dict) and n.get("sourceType") == "intake"
    ]
    assert intake_items == []
    for n in _walk(summary):
        if isinstance(n, dict) and n.get("tag") == "You told us":
            raise AssertionError(f"unexpected You told us evidence: {n}")
