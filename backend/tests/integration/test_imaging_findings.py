"""Imaging finding extraction and source resolution (US-010): AC-032 to AC-035."""

from typing import Any

from fastapi.testclient import TestClient

_SENTENCE_KEYS = ("sentence", "quotedSentence", "quote", "quotedText", "text")
_DATE_KEYS = ("date", "reportDate")


def _load(c: TestClient, patient: str) -> list[Any]:
    """Load a bundle; the response is an object holding a list under 'reports'."""
    r = c.post(
        "/api/ingest/bundles",
        json={"s3Keys": [f"synthetic-bundle-{patient.replace('-', '')}.json"]},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["failedFiles"] == [], r.text
    assert body["failureCount"] == 0, r.text
    reports = body["reports"]
    assert all(rep.get("skipped", []) == [] for rep in reports), r.text
    return reports


def _summary(c: TestClient, patient: str) -> dict[str, Any]:
    r = c.get(f"/api/patients/{patient}/case-summary")
    assert r.status_code == 200, r.text
    return r.json()


def _findings(summary: dict[str, Any]) -> list[dict[str, Any]]:
    for key, value in summary.items():
        if "finding" in key.lower() and isinstance(value, list):
            return value
    return []


def _pick(f: dict[str, Any], keys: tuple[str, ...]) -> Any:
    for k in keys:
        if f.get(k) is not None:
            return f[k]
    raise AssertionError(f"none of {keys} in {f}")


def _sentence(f: dict[str, Any]) -> str:
    return str(_pick(f, _SENTENCE_KEYS))


def _date(f: dict[str, Any]) -> str:
    return str(_pick(f, _DATE_KEYS))


def _modality(f: dict[str, Any]) -> str:
    return str(f["modality"]).lower().replace("-", "").replace(" ", "")


def _triples(patient_findings: list[dict[str, Any]]) -> list[tuple[str, str, str]]:
    return sorted((_sentence(f), _date(f)[:10], _modality(f)) for f in patient_findings)


def _timeline(c: TestClient, patient: str) -> list[dict[str, Any]]:
    r = c.get(f"/api/patients/{patient}/timeline")
    assert r.status_code == 200, r.text
    return r.json()["items"]


def _imaging_item(items: list[dict[str, Any]], date: str) -> dict[str, Any]:
    found = [
        i
        for i in items
        if str(i["date"]).startswith(date)
        and "imaging" in (i["category"] + " " + i["description"]).lower()
    ]
    assert len(found) == 1, f"expected one imaging item on {date}, got {found}"
    return found[0]


def test_tc145_one_phrase_produces_one_finding(auth_client: TestClient) -> None:
    _load(auth_client, "P-1001")
    findings = _findings(_summary(auth_client, "P-1001"))
    assert len(findings) == 1, findings
    assert _triples(findings) == [
        ("There is bone marrow edema in the left sacroiliac joint.", "2023-03-14", "mri")
    ]


def test_tc146_three_phrases_produce_three_findings(auth_client: TestClient) -> None:
    _load(auth_client, "P-1002")
    findings = _findings(_summary(auth_client, "P-1002"))
    assert len(findings) == 3, findings
    assert _triples(findings) == sorted(
        (s, "2022-06-02", "mri")
        for s in (
            "There is bone marrow edema along the right sacroiliac joint.",
            "No erosions are identified.",
            "Inflammatory change is on the iliac side only.",
        )
    )
    assert all("lumbar" not in _sentence(f).lower() for f in findings)


def test_tc148_second_report_finding_has_its_own_date_and_modality(
    auth_client: TestClient,
) -> None:
    _load(auth_client, "P-1003")
    findings = _findings(_summary(auth_client, "P-1003"))
    assert len(findings) == 2, findings
    assert _triples(findings) == sorted(
        [
            ("No erosions are seen.", "2021-01-05", "xray"),
            ("There is bone marrow edema in the right sacroiliac joint.", "2023-08-20", "mri"),
        ]
    )


def _link(f: dict[str, Any]) -> tuple[str, str]:
    if "sourceType" in f and "sourceRefId" in f:
        return f["sourceType"], f["sourceRefId"]
    links = f["sourceLinks"]
    assert links, f
    return links[0]["sourceType"], links[0]["sourceRefId"]


def test_tc149_resolving_a_finding_returns_text_and_highlight_range(
    auth_client: TestClient,
) -> None:
    _load(auth_client, "P-1001")
    findings = _findings(_summary(auth_client, "P-1001"))
    assert len(findings) == 1, findings
    source_type, ref = _link(findings[0])
    r = auth_client.get(f"/api/sources/{source_type}/{ref}")
    assert r.status_code == 200, r.text
    body = r.json()
    expected_text = (
        "Technique: MRI of the sacroiliac joints. There is bone marrow edema in the left "
        "sacroiliac joint. No other abnormality is described."
    )
    quoted = "There is bone marrow edema in the left sacroiliac joint."
    assert body["text"] == expected_text
    assert str(body["date"]).startswith("2023-03-14")
    assert body["sourceTag"]
    offsets = body["quoteOffsets"]
    assert len(offsets) == 1, offsets
    assert body["text"][offsets[0]["start"] : offsets[0]["end"]] == quoted


def test_tc150_unknown_finding_reference_is_not_found(auth_client: TestClient) -> None:
    _load(auth_client, "P-1001")
    findings = _findings(_summary(auth_client, "P-1001"))
    assert len(findings) == 1, findings
    source_type, _ = _link(findings[0])
    r = auth_client.get(f"/api/sources/{source_type}/NOPE-99999")
    assert r.status_code == 404, r.text
    assert "quoteOffsets" not in r.text
    assert "sacroiliac" not in r.text


def test_tc153_report_without_phrase_creates_no_findings(auth_client: TestClient) -> None:
    _load(auth_client, "P-1004")
    assert _findings(_summary(auth_client, "P-1004")) == []
    item = _imaging_item(_timeline(auth_client, "P-1004"), "2022-09-09")
    for key, value in item.items():
        if "finding" in key.lower():
            assert not value, item


def test_tc155_only_matching_report_gets_findings(auth_client: TestClient) -> None:
    _load(auth_client, "P-1005")
    findings = _findings(_summary(auth_client, "P-1005"))
    assert _triples(findings) == [
        ("There is bone marrow edema in the left sacroiliac joint.", "2023-05-03", "mri")
    ]
    items = _timeline(auth_client, "P-1005")
    _imaging_item(items, "2023-05-03")
    plain = _imaging_item(items, "2021-04-11")
    for key, value in plain.items():
        if "finding" in key.lower():
            assert not value, plain


def test_tc156_loading_same_report_twice_gives_identical_findings(
    auth_client: TestClient,
) -> None:
    _load(auth_client, "P-1002")
    before = _findings(_summary(auth_client, "P-1002"))
    assert len(before) == 3, before
    _load(auth_client, "P-1002")
    after = _findings(_summary(auth_client, "P-1002"))
    assert len(after) == 3, after
    assert _triples(after) == _triples(before)


def test_tc157_scoring_twice_leaves_findings_unchanged(auth_client: TestClient) -> None:
    _load(auth_client, "P-1002")
    body = {"asOfDate": "2023-12-31"}
    r = auth_client.post("/api/patients/P-1002/score", json=body)
    assert r.status_code == 200, r.text
    first = _findings(_summary(auth_client, "P-1002"))
    assert len(first) == 3, first
    r = auth_client.post("/api/patients/P-1002/score", json=body)
    assert r.status_code == 200, r.text
    second = _findings(_summary(auth_client, "P-1002"))
    assert len(second) == 3, second
    assert _triples(second) == _triples(first)
