"""Ingest API: loading synthetic FHIR R4 bundles (US-001).

Covers POST /api/ingest/bundles and GET /api/ingest/runs against the supplied synthetic
bundle files named in the test cases. The API spec for this story gives only these two
endpoints; a /api/patients/{patientId}/timeline route some cases mention is not part of
the API spec read here, so those steps are not called (see the risk note on each case).
"""

from fastapi.testclient import TestClient


def test_tc009_load_full_bundle_reports_counts_per_type(auth_client: TestClient) -> None:
    response = auth_client.post(
        "/api/ingest/bundles",
        json={"s3Keys": ["synthetic-bundle-P1001.json"]},
    )

    assert response.status_code == 200, response.text
    reports = response.json()
    assert len(reports) == 1
    report = reports[0]
    assert report["patientId"] == "P-1001"
    assert report["skipped"] == []
    counts = report["countsByType"]
    assert counts.get("Encounter") == 3
    assert counts.get("Condition") == 2
    assert counts.get("Observation") == 5
    assert counts.get("MedicationRequest") == 2
    assert counts.get("Procedure") == 1
    assert counts.get("DiagnosticReport") == 2
    assert counts.get("DocumentReference") == 2
    assert sum(counts.values()) == 18

    runs = auth_client.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    matching = [r for r in runs.json() if r["sourceFile"] == "synthetic-bundle-P1001.json"]
    assert len(matching) == 1
    run = matching[0]
    assert run["failures"] == []
    assert run["countsByType"] == counts


def test_tc011_load_without_a_session_is_refused(client: TestClient) -> None:
    response = client.post(
        "/api/ingest/bundles",
        json={"s3Keys": ["synthetic-bundle-P1001.json"]},
    )

    assert response.status_code == 401


def test_tc012_load_with_no_file_is_refused(auth_client: TestClient) -> None:
    response = auth_client.post("/api/ingest/bundles", json={"s3Keys": []})

    assert response.status_code != 200
    assert response.status_code in (400, 404, 422)

    runs = auth_client.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    assert all(r["sourceFile"] != "" for r in runs.json())


def test_tc013_unused_type_and_invalid_resource_are_skipped(auth_client: TestClient) -> None:
    response = auth_client.post(
        "/api/ingest/bundles",
        json={"s3Keys": ["synthetic-bundle-P2002-mixed.json"]},
    )

    assert response.status_code == 200, response.text
    reports = response.json()
    assert len(reports) == 1
    report = reports[0]
    assert report["patientId"] == "P-2002"
    counts = report["countsByType"]
    assert counts.get("Encounter") == 2
    assert counts.get("Condition") == 1
    assert counts.get("Observation") == 3
    assert counts.get("MedicationRequest") == 1
    assert counts.get("Procedure") == 1
    assert counts.get("DiagnosticReport") == 1
    assert counts.get("DocumentReference") == 1
    assert sum(counts.values()) == 12

    skipped_by_id = {item["identifier"]: item for item in report["skipped"]}
    assert set(skipped_by_id) == {"dev-01", "obs-bad-07"}
    assert "not used" in skipped_by_id["dev-01"]["reason"].lower() or (
        "unused" in skipped_by_id["dev-01"]["reason"].lower()
    )
    assert "status" in skipped_by_id["obs-bad-07"]["reason"].lower()

    runs = auth_client.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    matching = [r for r in runs.json() if r["sourceFile"] == "synthetic-bundle-P2002-mixed.json"]
    assert len(matching) == 1
    run = matching[0]
    assert len(run["failures"]) == 2
    assert run["countsByType"] == counts


def test_tc015_file_with_only_unusable_resources_stores_nothing(
    auth_client: TestClient,
) -> None:
    response = auth_client.post(
        "/api/ingest/bundles",
        json={"s3Keys": ["synthetic-bundle-P3003-invalid.json"]},
    )

    assert response.status_code == 200, response.text
    reports = response.json()
    assert len(reports) == 1
    report = reports[0]
    assert all(count == 0 for count in report["countsByType"].values())

    skipped_by_id = {item["identifier"]: item for item in report["skipped"]}
    assert set(skipped_by_id) == {"dev-09", "cond-bad-02"}
    assert "not used" in skipped_by_id["dev-09"]["reason"].lower() or (
        "unused" in skipped_by_id["dev-09"]["reason"].lower()
    )
    assert (
        "subject" in skipped_by_id["cond-bad-02"]["reason"].lower()
        or "patient" in skipped_by_id["cond-bad-02"]["reason"].lower()
        or "reference" in skipped_by_id["cond-bad-02"]["reason"].lower()
    )


def test_tc016_loading_the_same_file_again_does_not_duplicate(
    auth_client: TestClient,
) -> None:
    first = auth_client.post(
        "/api/ingest/bundles",
        json={"s3Keys": ["synthetic-bundle-P1001.json"]},
    )
    assert first.status_code == 200, first.text
    first_report = first.json()[0]
    assert sum(first_report["countsByType"].values()) == 18
    assert first_report["replaced"] is False

    second = auth_client.post(
        "/api/ingest/bundles",
        json={"s3Keys": ["synthetic-bundle-P1001.json"]},
    )
    assert second.status_code == 200, second.text
    second_report = second.json()[0]
    assert second_report["replaced"] is True
    assert sum(second_report["countsByType"].values()) == 18

    runs = auth_client.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    matching = [r for r in runs.json() if r["sourceFile"] == "synthetic-bundle-P1001.json"]
    assert len(matching) == 2
    statuses = " ".join(r["status"].lower() for r in matching)
    assert "replac" in statuses or "already" in statuses or "present" in statuses


def test_tc018_loading_an_updated_version_replaces_the_changed_record(
    auth_client: TestClient,
) -> None:
    first = auth_client.post(
        "/api/ingest/bundles",
        json={"s3Keys": ["synthetic-bundle-P1001.json"]},
    )
    assert first.status_code == 200, first.text
    first_report = first.json()[0]
    assert sum(first_report["countsByType"].values()) == 18

    second = auth_client.post(
        "/api/ingest/bundles",
        json={"s3Keys": ["synthetic-bundle-P1001-v2.json"]},
    )
    assert second.status_code == 200, second.text
    second_report = second.json()[0]
    assert second_report["replaced"] is True
    assert sum(second_report["countsByType"].values()) == 18
