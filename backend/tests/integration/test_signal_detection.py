"""Signal-map detection from records, claims and intake answers (US-008).

Covers POST /api/patients/{id}/score, GET /api/patients/{id}/case-summary,
GET /api/sources/{type}/{ref} and the portal intake routes. Patients are loaded from
synthetic bundle and claims files named after the patient, as the other tests do.
"""

from typing import Any

from fastapi.testclient import TestClient

AS_OF = "2024-01-01"


def _load(c: TestClient, patient: str, claims: bool = False) -> None:
    compact = patient.replace("-", "")
    response = c.post("/api/ingest/bundles", json={"s3Keys": [f"synthetic-bundle-{compact}.json"]})
    assert response.status_code == 200, response.text
    if claims:
        response = c.post("/api/ingest/claims", json={"s3Key": f"synthetic-claims-{compact}.csv"})
        assert response.status_code == 200, response.text


def _score(c: TestClient, patient: str) -> None:
    response = c.post(f"/api/patients/{patient}/score", json={"asOf": AS_OF, "asOfDate": AS_OF})
    assert response.status_code in (200, 201), response.text


def _summary(c: TestClient, patient: str) -> Any:
    response = c.get(f"/api/patients/{patient}/case-summary")
    assert response.status_code == 200, response.text
    return response.json()


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _text(node: Any) -> str:
    return " ".join(str(x) for x in _walk(node) if not isinstance(x, (dict, list))).lower()


def _signals(summary: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    for node in _walk(summary):
        if isinstance(node, dict):
            for key in ("signals", "detectedSignals"):
                value = node.get(key)
                if isinstance(value, list):
                    found.extend(s for s in value if isinstance(s, dict))
    return found


def _matching(summary: Any, *words: str) -> list[dict[str, Any]]:
    """Signals whose own text contains every word."""
    return [s for s in _signals(summary) if all(w in _text(s) for w in words)]


def _scored_summary(c: TestClient, patient: str, claims: bool = False) -> Any:
    _load(c, patient, claims)
    _score(c, patient)
    return _summary(c, patient)


def _issue_token(c: TestClient, patient: str) -> str:
    response = c.post(
        f"/api/patients/{patient}/links", json={"kind": "invite", "expiresInHours": 168}
    )
    assert response.status_code == 201, response.text
    return response.json()["token"]


def _answer(c: TestClient, tok: str, keyword: str, value: str) -> None:
    """Answer the question whose text mentions keyword."""
    nxt = c.get(f"/api/portal/{tok}/intake/next")
    assert nxt.status_code == 200, nxt.text
    question = nxt.json()
    qid = None
    for node in _walk(question):
        if isinstance(node, dict) and "questionId" in node:
            qid = node["questionId"]
            break
    if qid is None:
        qid = question.get("id")
    assert qid, question
    assert keyword in _text(question) or keyword in str(qid).lower(), question
    response = c.post(
        f"/api/portal/{tok}/intake/answers", json={"questionId": qid, "answer": value}
    )
    assert response.status_code in (200, 201), response.text


def test_tc127_back_pain_before_45_from_two_providers_gives_one_signal(
    auth_client: TestClient,
) -> None:
    summary = _scored_summary(auth_client, "P-2301")
    found = _matching(summary, "back pain", "under 45")
    assert len(found) == 1
    text = _text(found[0])
    assert "2016-02-14" in text
    assert "riverside clinic" in text
    assert "northgate physio" in text


def test_tc128_back_pain_first_recorded_at_45_or_later_gives_no_signal(
    auth_client: TestClient,
) -> None:
    summary = _scored_summary(auth_client, "P-2302")
    assert not _matching(summary, "back pain", "under 45")


def test_tc130_uveitis_record_and_psoriasis_claim_detected_and_linked(
    auth_client: TestClient,
) -> None:
    summary = _scored_summary(auth_client, "P-2401", claims=True)
    uveitis = _matching(summary, "uveitis")
    psoriasis = _matching(summary, "psoriasis")
    assert len(uveitis) == 1
    assert len(psoriasis) == 1
    assert uveitis[0] is not psoriasis[0]
    for word in ("bowel", "ibd", "enthesitis", "crohn", "colitis"):
        assert not _matching(summary, word)

    for signal, date, code in (
        (psoriasis[0], "2020-11-21", "l40.0"),
        (uveitis[0], "2019-06-09", "h20.00"),
    ):
        refs = [
            n
            for n in _walk(signal)
            if isinstance(n, dict) and n.get("sourceType") and n.get("sourceRefId")
        ]
        assert refs, signal
        response = auth_client.get(f"/api/sources/{refs[0]['sourceType']}/{refs[0]['sourceRefId']}")
        assert response.status_code == 200, response.text
        flat = _text(response.json())
        assert date in flat
        assert code in flat


def test_tc131_unrelated_eye_and_skin_codes_raise_no_signal(auth_client: TestClient) -> None:
    summary = _scored_summary(auth_client, "P-2402", claims=True)
    for word in ("uveitis", "psoriasis", "bowel", "enthesitis"):
        assert not _matching(summary, word)


def test_tc133_nsaid_fills_plus_rating_give_nsaid_response_signal(
    auth_client: TestClient,
) -> None:
    _load(auth_client, "P-2501")
    tok = _issue_token(auth_client, "P-2501")
    _answer(auth_client, tok, "nsaid", "Much better within two days")

    summary = _summary(auth_client, "P-2501")
    found = _matching(summary, "nsaid response")
    assert len(found) == 1
    text = _text(found[0])
    assert "naproxen" in text
    assert "much better within two days" in text


def test_tc134_nsaid_fills_without_rating_give_no_signal(auth_client: TestClient) -> None:
    summary = _scored_summary(auth_client, "P-2502")
    assert not _matching(summary, "nsaid response")


def test_tc136_crp_esr_and_hla_b27_detected_with_full_details(auth_client: TestClient) -> None:
    summary = _scored_summary(auth_client, "P-2601")

    crp = _matching(summary, "crp")
    assert crp
    text = _text(crp[0])
    for part in ("18", "mg/l", "0", "5", "2022-03-12"):
        assert part in text

    esr = _matching(summary, "esr")
    assert esr
    text = _text(esr[0])
    for part in ("32", "mm/h", "20", "2022-03-12"):
        assert part in text

    hla = _matching(summary, "hla-b27")
    assert hla
    text = _text(hla[0])
    assert "positive" in text
    assert "2022-04-02" in text


def test_tc137_different_laboratory_test_raises_no_signal(auth_client: TestClient) -> None:
    summary = _scored_summary(auth_client, "P-2602")
    for word in ("crp", "esr", "hla-b27"):
        assert not _matching(summary, word)


def test_tc139_repeated_visits_across_six_settings_give_care_seeking_signal(
    auth_client: TestClient,
) -> None:
    summary = _scored_summary(auth_client, "P-2701")
    found = _matching(summary, "care-seeking")
    assert len(found) == 1
    text = _text(found[0])
    assert "9" in text
    assert "6" in text
    assert "2020-01-05" in text
    assert "2022-08-20" in text
    assert "imaging" in text


def test_tc140_two_primary_care_visits_give_no_care_seeking_signal(
    auth_client: TestClient,
) -> None:
    summary = _scored_summary(auth_client, "P-2702")
    assert not _matching(summary, "care-seeking")


def test_tc142_five_answered_intake_items_become_you_told_us_signals(
    auth_client: TestClient,
) -> None:
    _load(auth_client, "P-2801")
    tok = _issue_token(auth_client, "P-2801")
    _answer(auth_client, tok, "stiffness", "60 minutes")
    _answer(auth_client, tok, "night", "Yes")
    _answer(auth_client, tok, "exercise", "Yes")
    _answer(auth_client, tok, "buttock", "Yes")
    _answer(auth_client, tok, "family", "Yes, mother has ankylosing spondylitis")

    summary = _summary(auth_client, "P-2801")
    found = _matching(summary, "you told us")
    assert len(found) == 5
    text = " ".join(_text(s) for s in found)
    for word in ("stiffness", "night", "exercise", "buttock", "family"):
        assert word in text


def test_tc143_not_sure_answer_is_not_detected_as_signal(auth_client: TestClient) -> None:
    _load(auth_client, "P-2802")
    tok = _issue_token(auth_client, "P-2802")
    _answer(auth_client, tok, "night", "I'm not sure")

    summary = _summary(auth_client, "P-2802")
    assert not _matching(summary, "you told us")
