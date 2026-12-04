"""Model score import and combination (US-011).

Covers POST /api/ingest/model-scores, POST /api/patients/{id}/score,
GET /api/patients/{id}/case-summary, GET /api/ingest/runs and
GET /api/condition-pack/active.
"""

from typing import Any

from fastapi.testclient import TestClient

AS_OF = "2024-03-15"
MODEL = "axspa-gbt"


def _bundle_key(patient: str) -> str:
    return f"synthetic-bundle-{patient.replace('-', '')}.json"


def _load_patients(c: TestClient, *patients: str) -> None:
    response = c.post("/api/ingest/bundles", json={"s3Keys": [_bundle_key(p) for p in patients]})
    assert response.status_code == 200, response.text


def _import(c: TestClient, key: str, version: str | None) -> Any:
    return c.post(
        "/api/ingest/model-scores",
        json={"s3Key": key, "modelName": MODEL, "modelVersion": version},
    )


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


def _numbers(node: Any) -> list[float]:
    return [
        float(x) for x in _walk(node) if isinstance(x, (int, float)) and not isinstance(x, bool)
    ]


def test_tc080_import_scores_and_list_patients_without_score(auth_client: TestClient) -> None:
    _load_patients(auth_client, "P-1001", "P-1002", "P-1003")

    response = _import(auth_client, "boosted_tree_scores_v2.csv", "2.1")
    assert response.status_code == 200, response.text
    report = response.json()
    assert report["scoresStored"] == 2
    assert report["modelName"] == MODEL
    assert report["modelVersion"] == "2.1"
    assert "P-1002" in report["patientsWithoutScore"]
    assert "P-1001" not in report["patientsWithoutScore"]
    assert "P-1003" not in report["patientsWithoutScore"]

    _score(auth_client, "P-1001")
    summary = _summary(auth_client, "P-1001")
    assert any(abs(n - 0.82) < 1e-9 for n in _numbers(summary))
    assert MODEL in _text(summary)
    assert "2.1" in _text(summary)


def test_tc081_import_refused_when_model_version_missing(auth_client: TestClient) -> None:
    _load_patients(auth_client, "P-1004")

    response = _import(auth_client, "scores_no_version.csv", None)
    assert response.status_code == 422, response.text
    assert "version" in response.text.lower()
    assert "scoresStored" not in response.text or '"scoresStored":0' in response.text.replace(
        " ", ""
    )

    summary = _summary(auth_client, "P-1004")
    assert not any(abs(n - 0.40) < 1e-9 for n in _numbers(summary))


def test_tc083_summary_shows_rules_model_score_and_combination_rule(
    auth_client: TestClient,
) -> None:
    _load_patients(auth_client, "P-1001", "P-1002", "P-1003")
    assert _import(auth_client, "boosted_tree_scores_v2.csv", "2.1").status_code == 200

    _score(auth_client, "P-1001")
    summary = _summary(auth_client, "P-1001")
    text = _text(summary)
    assert any(abs(n - 0.82) < 1e-9 for n in _numbers(summary))
    assert "rules" in text
    assert "combination" in text

    pack = auth_client.get("/api/condition-pack/active")
    assert pack.status_code == 200, pack.text
    body = pack.json()
    name = body.get("name") or body.get("packName")
    version = body.get("version") or body.get("packVersion")
    assert name and version
    assert str(name).lower() in text
    assert str(version).lower() in text


def test_tc085_tier_from_rules_alone_when_no_model_score(auth_client: TestClient) -> None:
    _load_patients(auth_client, "P-1001", "P-1002", "P-1003")
    assert _import(auth_client, "boosted_tree_scores_v2.csv", "2.1").status_code == 200

    _score(auth_client, "P-1002")
    summary = _summary(auth_client, "P-1002")
    text = _text(summary)
    assert "tier" in text
    assert "no model score" in text
    assert "rules" in text
    assert not any(abs(n - 0.82) < 1e-9 or abs(n - 0.15) < 1e-9 for n in _numbers(summary))


def test_tc087_scores_enter_only_as_imported_data(auth_client: TestClient) -> None:
    _load_patients(auth_client, "P-1003")

    response = _import(auth_client, "boosted_tree_scores_v3.csv", "3.0")
    assert response.status_code == 200, response.text
    report = response.json()
    assert report["scoresStored"] == 1
    assert report["modelName"] == MODEL
    assert report["modelVersion"] == "3.0"
    lowered = response.text.lower()
    for word in ("train", "fit", "retrain"):
        assert word not in lowered.replace("fitted", "")

    runs = auth_client.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    entries = runs.json()
    mine = [r for r in entries if r["id"] == report["ingestRunId"]]
    assert len(mine) == 1
    assert mine[0]["sourceFile"] == "boosted_tree_scores_v3.csv"
    assert "elapsedMs" in mine[0]
    assert mine[0]["countsByType"]
    for run in entries:
        assert "train" not in run["kind"].lower()


def test_tc088_training_material_submitted_to_import_is_refused(
    auth_client: TestClient,
) -> None:
    _load_patients(auth_client, "P-1003")

    response = _import(auth_client, "training_material.csv", "3.1")
    assert response.status_code == 422, response.text
    assert "score" in response.text.lower()

    summary = _summary(auth_client, "P-1003")
    assert "3.1" not in _text(summary)
