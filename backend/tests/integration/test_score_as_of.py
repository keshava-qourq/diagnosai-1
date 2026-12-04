"""As-of scoring (US-013): POST /api/patients/{patient_id}/score with a chosen date."""

import json
from typing import Any

from fastapi.testclient import TestClient

HERO = "synth-hero-01"


def _score(c: TestClient, patient: str, as_of: str) -> Any:
    response = c.post(f"/api/patients/{patient}/score", json={"asOf": as_of, "asOfDate": as_of})
    assert response.status_code in (200, 201), response.text
    return response.json()


def _blob(node: Any) -> str:
    return json.dumps(node)


def _evidence_blob(result: Any) -> str:
    """The evidence part of the result when it has one, else the whole result."""
    if isinstance(result, dict):
        for key, value in result.items():
            if "evidence" in str(key).lower():
                return _blob(value)
    return _blob(result)


def test_tc183_score_as_of_ignores_later_data(auth_client: TestClient) -> None:
    result = _score(auth_client, HERO, "2020-06-30")
    assert "2020-06-30" in _blob(result)
    evidence = _evidence_blob(result)
    assert "2019-02-12" in evidence
    assert "2019-11-20" in evidence
    for later in ("2020-08-05", "2020-09-14", "2021-03-03", "2022-01-14"):
        assert later not in evidence, later


def test_tc184_item_on_the_as_of_date_is_included(auth_client: TestClient) -> None:
    result = _score(auth_client, HERO, "2020-08-05")
    assert "2020-08-05" in _blob(result)
    evidence = _evidence_blob(result)
    assert "2020-08-05" in evidence
    assert "2019-02-12" in evidence
    assert "2019-11-20" in evidence
    for later in ("2020-09-14", "2021-03-03", "2022-01-14"):
        assert later not in evidence, later


def test_tc185_as_of_before_any_data_lists_no_evidence(auth_client: TestClient) -> None:
    result = _score(auth_client, HERO, "2015-01-01")
    assert "2015-01-01" in _blob(result)
    evidence = _evidence_blob(result)
    for later in (
        "2019-02-12",
        "2019-11-20",
        "2020-08-05",
        "2020-09-14",
        "2021-03-03",
        "2022-01-14",
    ):
        assert later not in evidence, later


def test_tc186_invalid_date_or_unknown_patient_is_refused(auth_client: TestClient) -> None:
    bad = auth_client.post(
        f"/api/patients/{HERO}/score", json={"asOf": "2020-02-31", "asOfDate": "2020-02-31"}
    )
    assert bad.status_code in (400, 422), bad.text
    assert "tier" not in bad.text.lower() or bad.status_code in (400, 422)

    unknown = auth_client.post(
        "/api/patients/synth-unknown-999/score",
        json={"asOf": "2020-06-30", "asOfDate": "2020-06-30"},
    )
    assert unknown.status_code == 404, unknown.text


def test_tc195_scoring_twice_gives_identical_results(auth_client: TestClient) -> None:
    first = _score(auth_client, HERO, "2021-12-31")
    second = _score(auth_client, HERO, "2021-12-31")
    assert first == second


def test_tc196_result_unchanged_after_scoring_another_date(auth_client: TestClient) -> None:
    first = _score(auth_client, HERO, "2020-06-30")
    middle = _score(auth_client, HERO, "2021-12-31")
    third = _score(auth_client, HERO, "2020-06-30")
    assert first == third
    assert "2020-09-14" in _evidence_blob(middle)
    assert "2020-09-14" not in _evidence_blob(third)
    assert "2020-08-05" not in _evidence_blob(third)
