"""Cohort evaluation (US-035): POST /api/evaluation/runs and GET /api/evaluation/runs/{id}."""

import secrets
import time
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

DATASET = "synthetic-labelled-cohort-v1"
PACK = "axspa-pack-1.0.0"
REFUSED = (401, 403)


def _sign_in(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _start(client: TestClient, headers: dict[str, str], threshold: float) -> str:
    started = time.monotonic()
    response = client.post("/api/evaluation/runs", json={"threshold": threshold}, headers=headers)
    assert response.status_code in (200, 201, 202), response.text
    assert time.monotonic() - started < 10
    run_id = response.json()["runId"]
    assert run_id
    return run_id


def _finish(client: TestClient, headers: dict[str, str], run_id: str) -> dict[str, Any]:
    deadline = time.monotonic() + 600
    while True:
        response = client.get(f"/api/evaluation/runs/{run_id}", headers=headers)
        assert response.status_code == 200, response.text
        body = response.json()
        if body["status"] == "complete":
            return body
        assert body["status"] in ("queued", "running"), body
        assert body.get("metrics") is None
        assert body.get("confusionMatrix") is None
        assert time.monotonic() < deadline, "evaluation run did not finish"
        time.sleep(1)


def _cells(matrix: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        matrix["truePositive"],
        matrix["falsePositive"],
        matrix["falseNegative"],
        matrix["trueNegative"],
    ]


def test_tc487_full_evaluation_run_reports_all_prd_metrics(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    run_id = _start(client, headers, 0.70)
    body = _finish(client, headers, run_id)
    metrics = body["metrics"]
    assert metrics is not None
    assert metrics["medianLeadTime"] is not None
    journeys = {j["journey"] for j in metrics["journeySensitivity"]}
    assert {"strong", "weak", "side_door"} <= journeys
    look_alikes = " ".join(r["lookAlikeType"].lower() for r in metrics["falseHighRates"])
    assert "fibromyalgia" in look_alikes
    assert "osteitis" in look_alikes
    assert metrics["ppvAtPrevalence"] is not None
    assert metrics["insufficientHistory"] is not None
    assert metrics["evidenceLinkCompleteness"] is not None
    assert abs(body["threshold"] - 0.70) < 1e-9
    again = client.get(f"/api/evaluation/runs/{run_id}", headers=headers).json()
    assert again["metrics"] == metrics


def test_tc489_unknown_run_is_not_found(client: TestClient, db_session: Session) -> None:
    headers = _sign_in(client, db_session, "clinician")
    response = client.get("/api/evaluation/runs/run-does-not-exist-999", headers=headers)
    assert response.status_code == 404, response.text
    assert "metrics" not in response.text.lower() or "null" in response.text.lower()
    assert "confusionMatrix" not in response.text
    assert "truePositive" not in response.text


def test_tc490_confusion_matrix_with_listable_patient_counts(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    run_id = _start(client, headers, 0.70)
    body = _finish(client, headers, run_id)
    matrix = body["confusionMatrix"]
    assert matrix is not None
    assert abs(matrix["threshold"] - 0.70) < 1e-9
    cells = _cells(matrix)
    assert sum(c["count"] for c in cells) == matrix["totalScored"]
    assert matrix["totalScored"] > 0
    for cell in cells:
        assert len(cell["patientIds"]) == cell["count"]


def test_tc492_run_at_new_threshold_recomputes_all_figures(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    first_id = _start(client, headers, 0.70)
    first = _finish(client, headers, first_id)
    assert abs(first["threshold"] - 0.70) < 1e-9
    assert abs(first["confusionMatrix"]["threshold"] - 0.70) < 1e-9

    second_id = _start(client, headers, 0.50)
    assert second_id != first_id
    second = _finish(client, headers, second_id)
    assert abs(second["threshold"] - 0.50) < 1e-9
    matrix = second["confusionMatrix"]
    assert abs(matrix["threshold"] - 0.50) < 1e-9
    metrics = second["metrics"]
    for item in metrics["journeySensitivity"]:
        assert abs(item["threshold"] - 0.50) < 1e-9
    for item in metrics["falseHighRates"]:
        assert abs(item["threshold"] - 0.50) < 1e-9
    assert sum(c["count"] for c in _cells(matrix)) == matrix["totalScored"]

    counts_first = [c["count"] for c in _cells(first["confusionMatrix"])]
    counts_second = [c["count"] for c in _cells(matrix)]
    assert counts_first != counts_second

    reread = client.get(f"/api/evaluation/runs/{first_id}", headers=headers).json()
    assert abs(reread["threshold"] - 0.70) < 1e-9
    assert reread["metrics"] == first["metrics"]
    assert reread["confusionMatrix"] == first["confusionMatrix"]


def test_tc494_result_is_labelled_synthetic_with_versions_and_note(
    client: TestClient, db_session: Session
) -> None:
    headers = _sign_in(client, db_session, "clinician")
    active = client.get("/api/condition-pack/active", headers=headers)
    assert active.status_code == 200, active.text
    assert PACK in active.text
    run_id = _start(client, headers, 0.70)
    body = _finish(client, headers, run_id)
    assert "synthetic" in body["syntheticLabel"].lower()
    assert body["datasetVersion"] == DATASET
    assert body["packVersion"] == PACK
    note = body["clinicalNote"].lower()
    assert "mechanical behaviour" in note
    assert "not clinical accuracy" in note
    again = client.get(f"/api/evaluation/runs/{run_id}", headers=headers).json()
    assert again["datasetVersion"] == DATASET
    assert again["packVersion"] == PACK
    assert "synthetic" in again["syntheticLabel"].lower()


def test_tc497_demo_viewer_is_refused_the_evaluation_endpoints(
    client: TestClient, db_session: Session
) -> None:
    clinician = _sign_in(client, db_session, "clinician")
    run_id = _start(client, clinician, 0.70)

    viewer = _sign_in(client, db_session, "demo-viewer")
    started = client.post("/api/evaluation/runs", json={"threshold": 0.70}, headers=viewer)
    assert started.status_code in REFUSED, started.text
    assert "runId" not in started.text

    read = client.get(f"/api/evaluation/runs/{run_id}", headers=viewer)
    assert read.status_code in REFUSED, read.text
    for word in ("metrics", "confusionMatrix", "patientIds", "truePositive"):
        assert word not in read.text
