"""Unit tests for the ingest endpoints: bundle load and the run log."""

import json

import pytest
from fastapi.testclient import TestClient

from app import ingest_service


def _bundle_bytes(patient_id: str = "pt-1") -> bytes:
    return json.dumps(
        {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": [
                {"resource": {"resourceType": "Patient", "id": patient_id}},
                {
                    "resource": {
                        "resourceType": "Observation",
                        "id": "obs-1",
                        "status": "final",
                        "code": {"text": "test"},
                        "subject": {"reference": f"Patient/{patient_id}"},
                    }
                },
            ],
        }
    ).encode()


@pytest.fixture
def stored_bundle_key(tmp_path, monkeypatch) -> str:
    """A bundle file on the fake storage the service reads from."""
    monkeypatch.setattr(ingest_service, "BUNDLE_STORAGE_DIR", str(tmp_path))
    key = "bundle-1.json"
    (tmp_path / key).write_bytes(_bundle_bytes())
    return key


def test_ac001_load_reports_counts_per_resource_type(
    auth_client: TestClient, stored_bundle_key: str
) -> None:
    response = auth_client.post("/api/ingest/bundles", json={"s3Keys": [stored_bundle_key]})

    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body["reports"]) == 1
    report = body["reports"][0]
    assert report["countsByType"] == {"Patient": 1, "Observation": 1}
    assert report["skipped"] == []
    assert report["replaced"] is False
    assert report["patientId"] == "pt-1"
    assert body["patientsLoaded"] == 1
    assert body["failureCount"] == 0


def test_ac002_single_missing_file_returns_the_error_code(auth_client: TestClient) -> None:
    response = auth_client.post("/api/ingest/bundles", json={"s3Keys": ["missing.json"]})

    assert response.status_code == 404


def test_ac002_single_unparseable_file_returns_the_error_code(
    auth_client: TestClient, tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(ingest_service, "BUNDLE_STORAGE_DIR", str(tmp_path))
    (tmp_path / "broken.json").write_bytes(b"not json")

    response = auth_client.post("/api/ingest/bundles", json={"s3Keys": ["broken.json"]})

    assert response.status_code == 422


def test_ac003_reloading_reports_replaced_true(
    auth_client: TestClient, stored_bundle_key: str
) -> None:
    first = auth_client.post("/api/ingest/bundles", json={"s3Keys": [stored_bundle_key]})
    second = auth_client.post("/api/ingest/bundles", json={"s3Keys": [stored_bundle_key]})

    assert first.json()["reports"][0]["replaced"] is False
    assert second.json()["reports"][0]["replaced"] is True


def test_ac001_run_log_lists_the_load_with_counts_and_elapsed_time(
    auth_client: TestClient, stored_bundle_key: str
) -> None:
    auth_client.post("/api/ingest/bundles", json={"s3Keys": [stored_bundle_key]})

    runs = auth_client.get("/api/ingest/runs").json()

    assert len(runs) == 1
    run = runs[0]
    assert run["sourceFile"] == stored_bundle_key
    assert run["status"] == "succeeded"
    assert run["countsByType"] == {"Patient": 1, "Observation": 1}
    assert run["elapsedMs"] >= 0
    assert run["failures"] == []
    assert run["patientsLoaded"] == 1
    assert run["failureCount"] == 0
    assert run["patientId"] == "pt-1"
    assert run["ingestToSummaryMs"] is None


def test_ac002_run_log_lists_failures_with_identifier_and_reason(
    auth_client: TestClient, tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(ingest_service, "BUNDLE_STORAGE_DIR", str(tmp_path))
    key = "with-bad-resource.json"
    body = json.dumps(
        {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": [
                {"resource": {"resourceType": "Patient", "id": "pt-9"}},
                {
                    "resource": {
                        "resourceType": "Immunization",
                        "id": "imm-1",
                        "status": "completed",
                    }
                },
            ],
        }
    ).encode()
    (tmp_path / key).write_bytes(body)

    auth_client.post("/api/ingest/bundles", json={"s3Keys": [key]})
    run = auth_client.get("/api/ingest/runs").json()[0]

    assert len(run["failures"]) == 1
    assert run["failures"][0]["identifier"] == "imm-1"
    assert run["failures"][0]["resourceType"] == "Immunization"


def test_without_a_token_the_endpoints_are_refused(client: TestClient) -> None:
    assert client.post("/api/ingest/bundles", json={"s3Keys": []}).status_code == 401
    assert client.get("/api/ingest/runs").status_code == 401


def test_ac004_claims_load_links_lines_and_ac005_reports_unmatched(
    auth_client: TestClient, stored_bundle_key: str, tmp_path
) -> None:
    auth_client.post("/api/ingest/bundles", json={"s3Keys": [stored_bundle_key]})
    lines = [
        {"patientId": "pt-1", "serviceDate": "2022-01-02", "procedureCodes": ["99213"]},
        {"patientId": "ghost", "serviceDate": "2022-01-03"},
    ]
    (tmp_path / "claims.json").write_text(json.dumps({"claims": lines}))

    response = auth_client.post("/api/ingest/claims", json={"s3Key": "claims.json"})

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["linesStored"] == 1
    assert len(body["patientIds"]) == 1
    assert body["errors"][0]["patientIdentifier"] == "ghost"
    runs = auth_client.get("/api/ingest/runs").json()
    assert any(r["sourceFile"] == "claims.json" for r in runs)


def test_ac004_claims_file_missing_or_unparseable(
    auth_client: TestClient, tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(ingest_service, "BUNDLE_STORAGE_DIR", str(tmp_path))
    assert auth_client.post("/api/ingest/claims", json={"s3Key": "x.json"}).status_code == 404
    (tmp_path / "bad.json").write_bytes(b"nope")
    assert auth_client.post("/api/ingest/claims", json={"s3Key": "bad.json"}).status_code == 422


def test_ac018_many_files_load_with_failures_reported_and_totals(
    auth_client: TestClient, tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(ingest_service, "BUNDLE_STORAGE_DIR", str(tmp_path))
    keys = []
    for n in range(5):
        key = f"bundle-c{n}.json"
        keys.append(key)
        content = b"broken" if n == 2 else _bundle_bytes(f"c-{n}")
        (tmp_path / key).write_bytes(content)

    response = auth_client.post("/api/ingest/bundles", json={"s3Keys": keys})

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["patientsLoaded"] == 4
    assert body["failureCount"] == 1
    assert [f["sourceFile"] for f in body["failedFiles"]] == ["bundle-c2.json"]
    assert body["failedFiles"][0]["reason"]
    resp = auth_client.get("/api/ingest/runs")
    assert resp.status_code == 200, resp.text
    run = resp.json()[0]
    assert run["patientsLoaded"] == 4
    assert run["failureCount"] == 1
    assert run["countsByType"] == {"Patient": 4, "Observation": 4}
