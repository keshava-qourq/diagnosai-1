"""Ingest API: loading synthetic claims (US-002).

Covers POST /api/ingest/claims, GET /api/ingest/runs, the patient timeline and the
source lookup, against the supplied synthetic files named in the test cases.
"""

from typing import Any

from fastapi.testclient import TestClient

BUNDLE = "synthetic-bundle-P1001.json"
CLAIMS = "synthetic-claims-P1001.csv"
UNMATCHED = "synthetic-claims-unmatched.csv"
MIXED = "synthetic-claims-mixed.csv"


def _load_bundle(c: TestClient) -> None:
    response = c.post("/api/ingest/bundles", json={"s3Keys": [BUNDLE]})
    assert response.status_code == 200, response.text
    reports = response.json()["reports"]
    assert len(reports) == 1
    assert reports[0]["patientId"] == "P-1001"
    assert sum(reports[0]["countsByType"].values()) > 0


def _load_claims(c: TestClient, key: str) -> dict[str, Any]:
    response = c.post("/api/ingest/claims", json={"s3Key": key})
    assert response.status_code == 200, response.text
    return response.json()


def _dicts(node: Any) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(node, dict):
        found.append(node)
        for value in node.values():
            found.extend(_dicts(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_dicts(value))
    return found


def _strings(item: dict[str, Any]) -> list[str]:
    return [v for v in item.values() if isinstance(v, str)]


def _claim_items(timeline: Any, date: str) -> list[dict[str, Any]]:
    """Timeline entries dated `date` (YYYY-MM-DD) that are tagged as coming from a claim."""
    result = []
    for item in _dicts(timeline):
        texts = _strings(item)
        if any(t.startswith(date) for t in texts) and any("claim" in t.lower() for t in texts):
            result.append(item)
    return result


def _timeline(c: TestClient, patient_id: str) -> Any:
    response = c.get(f"/api/patients/{patient_id}/timeline")
    assert response.status_code == 200, response.text
    return response.json()


def test_tc062_claims_load_stores_each_line_against_the_bundle_patient(
    auth_client: TestClient,
) -> None:
    _load_bundle(auth_client)

    report = _load_claims(auth_client, CLAIMS)
    assert report["linesStored"] == 3
    assert report["errors"] == []
    assert report["patientIds"] == ["P-1001"]

    timeline = _timeline(auth_client, "P-1001")
    for date in ("2023-03-14", "2023-05-02", "2023-06-20"):
        assert _claim_items(timeline, date), f"no claim item dated {date}"


def test_tc063_stored_claim_line_keeps_date_codes_type_and_provider(
    auth_client: TestClient,
) -> None:
    _load_bundle(auth_client)
    report = _load_claims(auth_client, CLAIMS)
    assert report["linesStored"] == 3

    timeline = _timeline(auth_client, "P-1001")
    items = _claim_items(timeline, "2023-03-14")
    assert items, "no claim item dated 2023-03-14"
    item = items[0]

    source_type = item.get("sourceType") or item.get("source_type")
    source_ref = item.get("sourceRefId") or item.get("source_ref_id") or item.get("sourceRef")
    assert source_type, f"timeline item has no source type: {item}"
    assert source_ref, f"timeline item has no source reference: {item}"

    response = auth_client.get(f"/api/sources/{source_type}/{source_ref}")
    assert response.status_code == 200, response.text
    body = response.json()
    flat = " ".join(str(v) for d in _dicts(body) for v in d.values()).lower()
    assert "2023-03-14" in flat
    assert "m54.5" in flat
    assert "99213" in flat
    assert "office" in flat
    assert "riverside rheumatology group" in flat


def test_tc065_claims_for_unknown_patient_are_reported_and_not_attached(
    auth_client: TestClient,
) -> None:
    _load_bundle(auth_client)

    report = _load_claims(auth_client, UNMATCHED)
    assert report["linesStored"] == 0
    assert report["patientIds"] == []
    identifiers = [e["patientIdentifier"] for e in report["errors"]]
    assert identifiers == ["P-9999"]

    timeline = _timeline(auth_client, "P-1001")
    assert not _claim_items(timeline, "2023-04-05")
    assert not _claim_items(timeline, "2023-05-09")

    runs = auth_client.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    matching = [r for r in runs.json() if r["sourceFile"] == UNMATCHED]
    assert matching, "no ingest run for the unmatched claims file"
    run = matching[0]
    assert any("P-9999" in f["identifier"] or "P-9999" in f["reason"] for f in run["failures"])


def test_tc066_mixed_claims_file_stores_matched_lines_and_reports_unmatched(
    auth_client: TestClient,
) -> None:
    _load_bundle(auth_client)

    report = _load_claims(auth_client, MIXED)
    assert report["linesStored"] == 2
    assert [e["patientIdentifier"] for e in report["errors"]] == ["P-9999"]

    timeline = _timeline(auth_client, "P-1001")
    assert _claim_items(timeline, "2023-03-14")
    assert _claim_items(timeline, "2023-05-02")
    assert not _claim_items(timeline, "2023-04-05")
