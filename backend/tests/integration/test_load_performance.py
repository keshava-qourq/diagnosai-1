"""Ingest timing and cohort load (US-006): AC-017 and AC-018."""

import secrets
import time
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient

from app.auth import USER_ROLE, ensure_user
from app.main import app

PATIENT = "synth-patient-0001"
BUNDLE = "bundle-synth-patient-0001.json"
CLAIMS = "claims-synth-patient-0001.csv"
COHORT_CLAIMS = "cohort-claims.csv"


def _load_bundles(c: TestClient, keys: list[str]) -> dict[str, Any]:
    response = c.post("/api/ingest/bundles", json={"s3Keys": keys})
    assert response.status_code == 200, response.text
    return response.json()


def _load_claims(c: TestClient, key: str) -> dict[str, Any]:
    response = c.post("/api/ingest/claims", json={"s3Key": key})
    assert response.status_code == 200, response.text
    return response.json()


def _runs(c: TestClient) -> list[dict[str, Any]]:
    response = c.get("/api/ingest/runs")
    assert response.status_code == 200, response.text
    return response.json()


def _patient_run(c: TestClient, stored: list[str] | None = None) -> float:
    """Ingest the single patient and open the summary; return the elapsed seconds."""
    start = time.monotonic()
    body = _load_bundles(c, [BUNDLE])
    assert body["failureCount"] == 0
    assert len(body["reports"]) == 1
    report = body["reports"][0]
    assert report["patientId"] == PATIENT
    assert report["skipped"] == []
    assert sum(report["countsByType"].values()) > 0
    if stored is not None:
        stored.append(str(sorted(report["countsByType"].items())))

    claims = _load_claims(c, CLAIMS)
    assert claims["linesStored"] == 40
    assert claims["errors"] == []
    assert claims["patientIds"] == [PATIENT]

    summary = c.get(f"/api/patients/{PATIENT}/case-summary")
    assert summary.status_code == 200, summary.text
    assert summary.json()
    return time.monotonic() - start


def _timed_runs(c: TestClient) -> list[dict[str, Any]]:
    return [
        r
        for r in _runs(c)
        if r.get("patientId") == PATIENT and r.get("ingestToSummaryMs") is not None
    ]


def test_tc222_single_patient_ingest_to_summary_under_60_seconds(
    auth_client: TestClient,
) -> None:
    elapsed = _patient_run(auth_client)
    assert elapsed < 60

    timed = _timed_runs(auth_client)
    assert timed, "no measured ingest-to-summary time in the run log"
    for run in timed:
        assert 0 < run["ingestToSummaryMs"] < 60000
    assert any(abs(r["ingestToSummaryMs"] / 1000 - elapsed) < 10 for r in timed)


def test_tc224_repeat_load_stays_under_60_seconds_and_logs_second_time(
    auth_client: TestClient,
) -> None:
    counts: list[str] = []
    first = _patient_run(auth_client, counts)
    assert first < 60
    assert len(_timed_runs(auth_client)) >= 1

    second = _patient_run(auth_client, counts)
    assert second < 60
    assert counts[0] == counts[1]

    timed = _timed_runs(auth_client)
    assert len(timed) >= 2
    assert all(r["ingestToSummaryMs"] < 60000 for r in timed)


def _cohort_keys(prefix: str, count: int) -> list[str]:
    return [f"bundle-synth-{prefix}-{i:04d}.json" for i in range(1, count + 1)]


def _assert_cohort_run_logged(c: TestClient) -> None:
    runs = [r for r in _runs(c) if r.get("patientsLoaded") == 3000]
    assert runs, "no run with 3000 patients loaded"
    run = runs[0]
    assert run["failureCount"] == 0
    assert run["elapsedMs"] >= 0


def test_tc225_full_cohort_load_completes_and_reports_totals(
    auth_client: TestClient,
) -> None:
    body = _load_bundles(auth_client, _cohort_keys("cohort", 3000))
    assert body["patientsLoaded"] == 3000
    assert body["failureCount"] == 0
    assert body["failedFiles"] == []
    assert body["elapsedMs"] >= 0
    assert all(r["skipped"] == [] for r in body["reports"])

    claims = _load_claims(auth_client, COHORT_CLAIMS)
    assert claims["errors"] == []

    _assert_cohort_run_logged(auth_client)


def test_tc226_cohort_load_with_20_users_on_the_system(
    auth_client: TestClient, db_session: Any
) -> None:
    pw = secrets.token_urlsafe(16)
    others: list[TestClient] = []
    for _ in range(19):
        email = f"user-{uuid4().hex[:12]}@example.com"
        ensure_user(db_session, email=email, password=pw, role=USER_ROLE)
        other = TestClient(app)
        resp = other.post("/auth/login", json={"email": email, "password": pw})
        assert resp.status_code == 200, resp.text
        other.headers["Authorization"] = f"Bearer {resp.json()['token']}"
        others.append(other)
    users = [auth_client, *others]

    for other in others:
        assert other.get("/api/worklist").status_code == 200

    body = _load_bundles(auth_client, _cohort_keys("cohort", 3000))
    assert body["patientsLoaded"] == 3000
    assert body["failureCount"] == 0

    for other in others:
        assert other.get("/api/worklist").status_code == 200

    claims = _load_claims(auth_client, COHORT_CLAIMS)
    assert claims["errors"] == []

    for user in users:
        response = user.get("/api/worklist")
        assert response.status_code == 200, response.text

    _assert_cohort_run_logged(auth_client)


def test_tc227_cohort_with_broken_files_completes_and_reports_failures(
    auth_client: TestClient,
) -> None:
    broken = {"bundle-synth-small-0007.json", "bundle-synth-small-0031.json"}
    body = _load_bundles(auth_client, _cohort_keys("small", 50))

    assert {f["sourceFile"] for f in body["failedFiles"]} == broken
    assert all(f["reason"] for f in body["failedFiles"])
    assert body["patientsLoaded"] == 48
    assert body["failureCount"] == 2
    assert body["elapsedMs"] >= 0

    runs = [r for r in _runs(auth_client) if r.get("patientsLoaded") == 48]
    assert runs, "no run with 48 patients loaded"
    run = runs[0]
    assert run["failureCount"] == 2
    assert run["elapsedMs"] >= 0
