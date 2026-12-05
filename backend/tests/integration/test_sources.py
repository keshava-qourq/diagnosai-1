"""Source resolution and evidence-link completeness (US-014): AC-048, AC-049."""

import secrets
import time
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from app.auth import ensure_user

AS_OF = "2024-03-01"
THRESHOLD = 0.60
REFUSED = (401, 403)
DONE_STATES = ("complete", "completed", "done", "finished", "succeeded", "success")


def _load(c: TestClient, patient: str) -> None:
    compact = patient.replace("-", "")
    r = c.post("/api/ingest/bundles", json={"s3Keys": [f"synthetic-bundle-{compact}.json"]})
    assert r.status_code == 200, r.text
    r = c.post("/api/ingest/claims", json={"s3Key": f"synthetic-claims-{compact}.csv"})
    assert r.status_code == 200, r.text


def _score(c: TestClient, patient: str) -> None:
    r = c.post(f"/api/patients/{patient}/score", json={"asOf": AS_OF, "asOfDate": AS_OF})
    assert r.status_code in (200, 201), r.text


def _summary(c: TestClient, patient: str) -> Any:
    r = c.get(f"/api/patients/{patient}/case-summary")
    assert r.status_code == 200, r.text
    return r.json()


def _walk(node: Any) -> list[Any]:
    found: list[Any] = [node]
    if isinstance(node, dict):
        for value in node.values():
            found.extend(_walk(value))
    elif isinstance(node, list):
        for value in node:
            found.extend(_walk(value))
    return found


def _evidence(summary: Any) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for node in _walk(summary):
        if isinstance(node, dict):
            for key, value in node.items():
                if "evidence" in key.lower() and isinstance(value, list):
                    items.extend(v for v in value if isinstance(v, dict))
    return items


def _refs(item: dict[str, Any]) -> list[dict[str, Any]]:
    refs: list[dict[str, Any]] = []
    for node in _walk(item):
        if isinstance(node, dict) and "sourceType" in node and "sourceRefId" in node:
            refs.append(node)
    return refs


def _ref_date(ref: dict[str, Any], item: dict[str, Any]) -> Any:
    return ref.get("date") or item.get("date")


def _resolve(c: TestClient, ref: dict[str, Any]) -> Any:
    return c.get(f"/api/sources/{ref['sourceType']}/{ref['sourceRefId']}")


def _signed_in(client: TestClient, db_session: Session, role: str) -> dict[str, str]:
    email = f"{role}-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role=role)
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    tok = r.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _run_to_finish(
    c: TestClient, headers: dict[str, str], threshold: float = THRESHOLD
) -> dict[str, Any]:
    r = c.post("/api/evaluation/runs", headers=headers, json={"threshold": threshold})
    assert r.status_code in (200, 201, 202), r.text
    started = r.json()
    run_id = started.get("runId") or started.get("id")
    assert run_id, started
    body: dict[str, Any] = {}
    for _ in range(120):
        g = c.get(f"/api/evaluation/runs/{run_id}", headers=headers)
        assert g.status_code == 200, g.text
        body = g.json()
        if str(body.get("status", "")).lower() in DONE_STATES:
            return body
        time.sleep(1)
    raise AssertionError(f"run did not finish: {body}")


def _find_key(node: Any, part: str) -> Any:
    for n in _walk(node):
        if isinstance(n, dict):
            for k, v in n.items():
                if part in k.lower():
                    return v
    raise AssertionError(f"no key containing {part!r} in {node}")


def _as_percent(value: Any) -> float:
    v = float(value)
    return v * 100 if v <= 1.0 else v


def test_tc112_every_evidence_item_links_to_a_dated_source(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    client.headers.update(headers)
    _load(client, "P-1001")
    _score(client, "P-1001")
    items = _evidence(_summary(client, "P-1001"))
    assert len(items) >= 3, items
    for item in items:
        refs = _refs(item)
        assert refs, item
        assert any(_ref_date(r, item) for r in refs), item
    first = items[0]
    ref = _refs(first)[0]
    r = _resolve(client, ref)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["date"]
    assert body["sourceTag"]
    assert body["rawValues"]
    shown = _ref_date(ref, first)
    assert str(body["date"])[:10] == str(shown)[:10]


def test_tc113_each_kind_of_source_resolves(client: TestClient, db_session: Session) -> None:
    headers = _signed_in(client, db_session, "clinician")
    client.headers.update(headers)
    _load(client, "P-1002")
    _score(client, "P-1002")
    summary = _summary(client, "P-1002")
    refs: dict[str, dict[str, Any]] = {}
    for node in _walk(summary):
        if isinstance(node, dict) and "sourceType" in node and "sourceRefId" in node:
            refs.setdefault(node["sourceType"], node)
    for kind in ("record", "claim", "intake"):
        assert kind in refs, (kind, list(refs))
        r = _resolve(client, refs[kind])
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["date"]
        assert body["sourceTag"]
        if kind == "intake":
            assert body["question"]
            assert body["answer"]
    # the quoted report sentence: a reference whose source carries text and offsets
    quoted = None
    for node in _walk(summary):
        if isinstance(node, dict) and "sourceType" in node and "sourceRefId" in node:
            r = _resolve(client, node)
            if r.status_code == 200 and r.json().get("quoteOffsets"):
                quoted = r.json()
                break
    assert quoted is not None
    assert quoted["text"]
    assert quoted["date"]
    assert quoted["sourceTag"]
    off = quoted["quoteOffsets"][0]
    assert quoted["text"][off["start"] : off["end"]]


def test_tc114_unknown_source_reference_is_not_found(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    r = client.get("/api/sources/claim/CL-DOES-NOT-EXIST-999", headers=headers)
    assert r.status_code == 404, r.text
    assert "rawValues" not in r.text
    assert "sourceTag" not in r.text


def test_tc115_demo_viewer_cannot_read_the_evidence_list(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "demo-viewer")
    r = client.get("/api/patients/P-1001/case-summary", headers=headers)
    assert r.status_code in REFUSED, r.text
    assert "sourceRefId" not in r.text
    assert "vidence" not in r.text


def test_tc116_request_without_a_session_is_refused(client: TestClient) -> None:
    r = client.get("/api/patients/P-1001/case-summary")
    assert r.status_code in REFUSED, r.text
    assert "sourceRefId" not in r.text
    assert "vidence" not in r.text


def test_tc120_completeness_metric_reports_percentage_and_target(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    client.headers.update(headers)
    for patient in ("P-1001", "P-1002", "P-1003"):
        _load(client, patient)
    body = _run_to_finish(client, headers)
    completeness = _find_key(body, "completeness")
    if isinstance(completeness, dict):
        value = _find_key(completeness, "percent")
        target = _find_key(completeness, "target")
        failing = _find_key(completeness, "fail")
    else:
        value = completeness
        target = _find_key(body, "target")
        failing = _find_key(body, "fail")
    assert _as_percent(value) == 100.0
    assert _as_percent(target) == 100.0
    assert failing == []


def test_tc121_evidence_without_resolvable_link_is_listed(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    client.headers.update(headers)
    for patient in ("P-1001", "P-1002", "P-1003"):
        _load(client, patient)
    _score(client, "P-1003")
    claim_ref = None
    for item in _evidence(_summary(client, "P-1003")):
        for ref in _refs(item):
            if ref["sourceType"] == "claim":
                claim_ref = ref["sourceRefId"]
                break
        if claim_ref:
            break
    assert claim_ref, "P-1003 has no evidence item backed by a claim line"

    deleted = 0
    insp = inspect(db_session.get_bind())
    for table in insp.get_table_names():
        if "claim" not in table.lower():
            continue
        for col in insp.get_columns(table):
            if (
                deleted
                or "char" not in str(col["type"]).lower()
                and "text" not in str(col["type"]).lower()
            ):
                continue
            res = db_session.execute(
                text(f'DELETE FROM "{table}" WHERE "{col["name"]}" = :ref'),
                {"ref": claim_ref},
            )
            deleted += res.rowcount or 0
    assert deleted >= 1
    assert _resolve(client, {"sourceType": "claim", "sourceRefId": claim_ref}).status_code == 404

    body = _run_to_finish(client, headers)
    completeness = _find_key(body, "completeness")
    value = _find_key(completeness, "percent") if isinstance(completeness, dict) else completeness
    assert _as_percent(value) < 100.0
    failing = _find_key(body, "fail")
    assert len(failing) == 1, failing
    assert "P-1003" in str(failing[0])
    assert claim_ref in str(failing[0])


def test_tc122_demo_viewer_cannot_start_an_evaluation(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "demo-viewer")
    r = client.post("/api/evaluation/runs", headers=headers, json={"threshold": THRESHOLD})
    assert r.status_code in REFUSED, r.text
    assert "runId" not in r.text


def test_tc123_unknown_evaluation_run_is_not_found(client: TestClient, db_session: Session) -> None:
    headers = _signed_in(client, db_session, "clinician")
    r = client.get("/api/evaluation/runs/RUN-NOT-REAL-777", headers=headers)
    assert r.status_code == 404, r.text
    assert "ompleteness" not in r.text


MARCUS = "synth-hero-01"
MAYA = "synth-hero-04"
HANNAH = "synth-hero-03"
MARCUS_AS_OF = "2022-06-14"


def _score_at(c: TestClient, headers: dict[str, str], patient: str, as_of: str) -> None:
    r = c.post(
        f"/api/patients/{patient}/score",
        headers=headers,
        json={"asOf": as_of, "asOfDate": as_of},
    )
    assert r.status_code in (200, 201), r.text


def _summary_h(c: TestClient, headers: dict[str, str], patient: str) -> Any:
    r = c.get(f"/api/patients/{patient}/case-summary", headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


def _item_ref(summary: Any, word: str) -> dict[str, Any]:
    for item in _evidence(summary):
        if word in str(item).lower():
            refs = _refs(item)
            assert refs, item
            return refs[0]
    raise AssertionError(f"no evidence item mentioning {word!r}")


def _get(c: TestClient, headers: dict[str, str], ref: dict[str, Any]) -> Any:
    r = c.get(f"/api/sources/{ref['sourceType']}/{ref['sourceRefId']}", headers=headers)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["date"]
    assert body["sourceTag"]
    return body


def test_tc322_evidence_item_resolves_to_its_fhir_record(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    _score_at(client, headers, MARCUS, MARCUS_AS_OF)
    ref = _item_ref(_summary_h(client, headers, MARCUS), "hla-b27")
    assert ref["sourceType"] == "record"
    body = _get(client, headers, ref)
    assert body["rawValues"]


def test_tc323_claim_line_and_intake_evidence_resolve(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    _score_at(client, headers, MARCUS, MARCUS_AS_OF)
    ref = _item_ref(_summary_h(client, headers, MARCUS), "nsaid")
    assert ref["sourceType"] == "claim"
    body = _get(client, headers, ref)
    assert body["rawValues"]

    _score_at(client, headers, MAYA, "2025-03-01")
    ref = _item_ref(_summary_h(client, headers, MAYA), "stiff")
    assert ref["sourceType"] == "intake"
    body = _get(client, headers, ref)
    assert body["question"]
    assert "60" in str(body["answer"])


def test_tc324_lookup_refused_without_sign_in_and_unknown_reference_not_found(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    _score_at(client, headers, MARCUS, MARCUS_AS_OF)
    ref = _item_ref(_summary_h(client, headers, MARCUS), "hla-b27")
    anon = client.get(f"/api/sources/{ref['sourceType']}/{ref['sourceRefId']}")
    assert anon.status_code in REFUSED, anon.text
    assert "rawValues" not in anon.text
    assert "sourceTag" not in anon.text

    r = client.get("/api/sources/record/does-not-exist-999", headers=headers)
    assert r.status_code == 404, r.text
    assert "rawValues" not in r.text
    assert "sourceTag" not in r.text


def test_tc327_imaging_finding_returns_report_text_and_quote_position(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    _score_at(client, headers, HANNAH, "2025-06-30")
    summary = _summary_h(client, headers, HANNAH)
    sentence = "Sclerosis is seen on the iliac side only, with no erosions."
    found = None
    for node in _walk(summary):
        if isinstance(node, dict) and "sourceType" in node and "sourceRefId" in node:
            r = client.get(
                f"/api/sources/{node['sourceType']}/{node['sourceRefId']}",
                headers=headers,
            )
            if r.status_code == 200 and r.json().get("quoteOffsets"):
                body = r.json()
                off = body["quoteOffsets"][0]
                if body["text"][off["start"] : off["end"]] == sentence:
                    found = body
                    break
    assert found is not None, "no imaging finding resolves to the quoted sentence"
    assert sentence in found["text"]
    assert str(found["date"])[:10] == "2023-06-09"
    assert found["sourceTag"]


def test_tc329_opening_a_source_does_not_change_the_case_summary(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    _score_at(client, headers, MARCUS, MARCUS_AS_OF)
    first = _summary_h(client, headers, MARCUS)
    _get(client, headers, _item_ref(first, "hla-b27"))
    second = _summary_h(client, headers, MARCUS)
    assert second == first


def test_tc331_every_top_evidence_item_for_marcus_resolves(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    _score_at(client, headers, MARCUS, MARCUS_AS_OF)
    items = _evidence(_summary_h(client, headers, MARCUS))
    assert len(items) == 5, items
    expected = (
        ("back pain", "claim"),
        ("nsaid", "claim"),
        ("hla-b27", "record"),
        ("uveitis", "record"),
        ("crp", "record"),
    )
    for item, (word, kind) in zip(items, expected, strict=True):
        assert word in str(item).lower(), (word, item)
        refs = _refs(item)
        assert refs, item
        assert refs[0]["sourceType"] == kind, refs[0]
        body = _get(client, headers, refs[0])
        assert body["rawValues"]


def test_tc332_cohort_evidence_link_completeness_is_100_percent(
    client: TestClient, db_session: Session
) -> None:
    headers = _signed_in(client, db_session, "clinician")
    body = _run_to_finish(client, headers, 0.5)
    completeness = _find_key(body, "completeness")
    if isinstance(completeness, dict):
        value = _find_key(completeness, "percent")
        failing = _find_key(completeness, "fail")
    else:
        value = completeness
        failing = _find_key(body, "fail")
    assert _as_percent(value) == 100.0
    assert failing == []
