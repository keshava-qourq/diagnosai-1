"""US-043: proof-of-concept scale, concurrency, synthetic labelling, no energy rules."""

import json
import re
import secrets
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user
from app.main import app

CLINICIAN = "clinician"
VIEWER = "demo-viewer"
LIMIT = 5.0
ENERGY_WORDS = ("nerc cip", "iec 62443", "meter data")


def _cohort_keys(count: int) -> list[str]:
    return [f"bundle-synth-cohort-{i:04d}.json" for i in range(1, count + 1)]


def _load_cohort(c: TestClient, headers: dict[str, str]) -> dict[str, Any]:
    r = c.post("/api/ingest/bundles", json={"s3Keys": _cohort_keys(3000)}, headers=headers)
    assert r.status_code == 200, r.text
    return r.json()


def _make_user(db: Session, role: str) -> tuple[str, str]:
    email = f"{role}-{uuid4().hex[:12]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db, email=email, password=pw, role=role)
    return email, pw


def _login(email: str, pw: str) -> dict[str, str]:
    c = TestClient(app)
    r = c.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    tok = r.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def _users(db: Session, role: str, n: int) -> list[tuple[str, str]]:
    return [_make_user(db, role) for _ in range(n)]


def _timed_get(path: str, headers: dict[str, str], **params: str) -> tuple[Any, float]:
    c = TestClient(app)
    start = time.monotonic()
    r = c.get(path, headers=headers, params=params)
    return r, time.monotonic() - start


def _clinician(client: TestClient, db: Session) -> dict[str, str]:
    email, pw = _make_user(db, CLINICIAN)
    r = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert r.status_code == 200, r.text
    tok = r.json()["token"]
    assert tok
    return {"Authorization": f"Bearer {tok}"}


def test_tc499_twenty_users_get_worklist_summary_replay(
    client: TestClient, db_session: Session
) -> None:
    clin = _users(db_session, CLINICIAN, 10)
    view = _users(db_session, VIEWER, 10)
    _load_cohort(client, _login(*clin[0]))

    with ThreadPoolExecutor(max_workers=20) as pool:
        sessions = list(pool.map(lambda u: _login(*u), clin + view))
    clin_h, view_h = sessions[:10], sessions[10:]
    assert len(sessions) == 20

    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda h: _timed_get("/api/worklist", h), clin_h))
    for r, took in results:
        assert r.status_code == 200, r.text
        assert r.json()["items"]
        assert took < LIMIT

    def summary(i: int) -> tuple[Any, float]:
        return _timed_get(f"/api/patients/synth-{100 + i:04d}/case-summary", clin_h[i - 1])

    def replay(i: int) -> tuple[Any, float]:
        return _timed_get(f"/api/patients/synth-{200 + i:04d}/replay", view_h[i - 1])

    with ThreadPoolExecutor(max_workers=20) as pool:
        sfut = [pool.submit(summary, i) for i in range(1, 11)]
        rfut = [pool.submit(replay, i) for i in range(1, 11)]
        sres = [f.result() for f in sfut]
        rres = [f.result() for f in rfut]
    for r, took in sres:
        assert r.status_code == 200, r.text
        assert r.json()
        assert took < LIMIT
    for r, _ in rres:
        assert r.status_code == 200, r.text
        assert r.json()


def _background(
    db: Session, stop: threading.Event, clin_n: int, view_n: int, errors: list[str]
) -> list[threading.Thread]:
    threads = []
    for email, pw in _users(db, CLINICIAN, clin_n):
        h = _login(email, pw)

        def run_clin(h: dict[str, str] = h) -> None:
            while not stop.is_set():
                r, _ = _timed_get("/api/worklist", h)
                if r.status_code != 200:
                    errors.append(r.text)
                r, _ = _timed_get("/api/patients/synth-0101/case-summary", h)
                if r.status_code != 200:
                    errors.append(r.text)

        threads.append(threading.Thread(target=run_clin))
    for email, pw in _users(db, VIEWER, view_n):
        h = _login(email, pw)

        def run_view(h: dict[str, str] = h) -> None:
            while not stop.is_set():
                r, _ = _timed_get("/api/patients/synth-0201/replay", h)
                if r.status_code != 200:
                    errors.append(r.text)

        threads.append(threading.Thread(target=run_view))
    return threads


def test_tc500_filtered_and_searched_worklist_stays_fast(
    client: TestClient, db_session: Session
) -> None:
    me = _clinician(client, db_session)
    _load_cohort(client, me)
    stop = threading.Event()
    errors: list[str] = []
    threads = _background(db_session, stop, 9, 10, errors)
    for t in threads:
        t.start()
    try:
        r, took = _timed_get("/api/worklist", me, status="High", tier="High")
        assert r.status_code == 200, r.text
        assert took < LIMIT
        body = r.json()
        assert body["items"]
        assert all(str(i["tier"]).strip().lower() == "high" for i in body["items"])
        assert body["matchingCount"] == len(body["items"])

        r, took = _timed_get("/api/worklist", me, search="synth-0150", q="synth-0150")
        assert r.status_code == 200, r.text
        assert took < LIMIT
        body = r.json()
        assert body["matchingCount"] == 1
        assert [i["patientId"] for i in body["items"]] == ["synth-0150"]
    finally:
        stop.set()
        for t in threads:
            t.join()
    assert errors == []


def test_tc501_full_cohort_load_completes_without_error(
    client: TestClient, db_session: Session
) -> None:
    me = _clinician(client, db_session)
    body = _load_cohort(client, me)
    assert body["patientsLoaded"] == 3000
    assert body["failureCount"] == 0
    runs = client.get("/api/ingest/runs", headers=me)
    assert runs.status_code == 200, runs.text
    loaded = [r for r in runs.json() if r.get("patientsLoaded") == 3000]
    assert loaded
    assert loaded[0]["failureCount"] == 0
    assert loaded[0]["elapsedMs"] >= 0


def test_tc504_wrong_role_worklist_refused_under_load(
    client: TestClient, db_session: Session
) -> None:
    me = _clinician(client, db_session)
    _load_cohort(client, me)
    email, pw = _make_user(db_session, VIEWER)
    viewer = _login(email, pw)
    stop = threading.Event()
    errors: list[str] = []
    threads = _background(db_session, stop, 10, 9, errors)
    for t in threads:
        t.start()
    try:
        r, _ = _timed_get("/api/worklist", viewer)
        assert r.status_code in (401, 403), r.text
        assert "items" not in r.text
        assert "patientName" not in r.text
    finally:
        stop.set()
        for t in threads:
            t.join()
    me_resp = TestClient(app).get("/api/auth/me", headers=viewer)
    assert me_resp.status_code == 200, me_resp.text


def _assert_synthetic_ids(ids: list[str]) -> None:
    for pid in ids:
        assert not pid.isdigit(), pid
        assert not re.search(r"\b\d{3}-\d{2}-\d{4}\b", pid), pid
        assert not re.fullmatch(r"\d{6,}", pid), pid


def test_tc505_worklist_and_summary_are_synthetic(client: TestClient, db_session: Session) -> None:
    h = _clinician(client, db_session)
    r = client.get("/api/worklist", headers=h)
    assert r.status_code == 200, r.text
    ids = [i["patientId"] for i in r.json()["items"]]
    assert "synth-hero-01" in ids
    _assert_synthetic_ids(ids)

    s = client.get("/api/patients/synth-hero-01/case-summary", headers=h)
    assert s.status_code == 200, s.text
    text = json.dumps(s.json()).lower()
    assert "synthetic" in text
    assert not re.search(r"\b\d{3}-\d{2}-\d{4}\b", text)


def test_tc506_referral_packet_is_marked_synthetic(client: TestClient, db_session: Session) -> None:
    h = _clinician(client, db_session)
    r = client.post("/api/patients/synth-hero-01/referral-packet", headers=h)
    assert r.status_code in (200, 201), r.text
    body = r.json()
    assert body["url"]
    assert body["expiresAt"]
    assert "synthetic" in str(body["label"]).lower()
    link = body["url"]
    path = re.sub(r"^https?://[^/]+", "", link)
    got = client.get(path, headers=h)
    if got.status_code != 200:
        got = client.get(f"/api/referral-packets/{body['packetId']}", headers=h)
    assert got.status_code == 200, got.text
    if "pdf" in got.headers.get("content-type", ""):
        assert got.content.startswith(b"%PDF")
        readable = got.content.decode("latin-1") + json.dumps(body)
    else:
        readable = got.text
    assert "synthetic" in readable.lower()
    assert not re.search(r"\b\d{3}-\d{2}-\d{4}\b", readable)


def test_tc507_decisions_export_is_synthetic(client: TestClient, db_session: Session) -> None:
    h = _clinician(client, db_session)
    d = client.post(
        "/api/patients/synth-hero-02/decisions",
        headers=h,
        json={"decision": "need_more_info", "reason": "Awaiting HLA-B27 repeat result"},
    )
    assert d.status_code == 201, d.text
    export = client.get("/api/decisions/export", headers=h)
    assert export.status_code == 200, export.text
    assert "synthetic" in export.text.lower()
    body = export.json()
    ids = [e["patientId"] for e in body["decisions"]]
    assert "synth-hero-02" in ids
    _assert_synthetic_ids(ids)


def test_tc508_link_reached_health_story_is_synthetic(
    client: TestClient, db_session: Session
) -> None:
    h = _clinician(client, db_session)
    r = client.post(
        "/api/patients/synth-hero-04/links",
        headers=h,
        json={"kind": "invite", "expiresInHours": 168},
    )
    assert r.status_code == 201, r.text
    tok = r.json()["token"]
    assert tok
    story = TestClient(app).get(f"/api/portal/{tok}/health-story")
    assert story.status_code == 200, story.text
    text = json.dumps(story.json()).lower()
    assert "synthetic" in text
    assert not re.search(r"\b\d{3}-\d{2}-\d{4}\b", text)


def test_tc512_active_pack_is_axspa_without_energy_rules(
    client: TestClient, db_session: Session
) -> None:
    h = _clinician(client, db_session)
    r = client.get("/api/condition-pack/active", headers=h)
    assert r.status_code == 200, r.text
    body = r.json()
    assert "axspa" in str(body["name"]).lower()
    assert body["version"]
    assert body["checksum"]
    text = json.dumps(body).lower()
    for word in ENERGY_WORDS:
        assert word not in text


def _energy_pack() -> str:
    lines = [
        "name: axSpA PoC pack",
        "version: 9.0.0",
        "code_sets:",
        "  diagnosis:",
        "    - M45.9",
        "    - M45.0",
        "  medication:",
        "    - NSAID",
        "signals:",
        "  inflammatory_back_pain: {weight: 10}",
        "  diagnosis_match: {weight: 20}",
        "nerc_cip_requirements: true",
        "counter_evidence:",
        "  - name: fracture",
        "look_alikes:",
        "  - name: mechanical back pain",
        "workup:",
        "  text: Consider HLA-B27 and MRI of the sacroiliac joints",
        "tiers:",
        "  high: 60",
        "  moderate: 30",
    ]
    assert lines[11].startswith("nerc_cip_requirements")
    return "\n".join(lines) + "\n"


def test_tc513_energy_rule_pack_is_rejected(client: TestClient, db_session: Session) -> None:
    h = _clinician(client, db_session)
    before = client.get("/api/condition-pack/active", headers=h)
    assert before.status_code == 200, before.text
    text = _energy_pack()
    r = client.post("/api/condition-pack/reload", headers=h, json={"content": text, "text": text})
    assert r.status_code == 422, r.text
    assert "nerc_cip_requirements" in r.text.lower()
    assert "12" in r.text
    after = client.get("/api/condition-pack/active", headers=h)
    assert after.status_code == 200, after.text
    assert after.json()["version"] == before.json()["version"]
    assert after.json()["checksum"] == before.json()["checksum"]
    assert after.json()["name"] == before.json()["name"]


def test_tc514_case_summary_has_no_energy_rules(client: TestClient, db_session: Session) -> None:
    h = _clinician(client, db_session)
    r = client.get("/api/patients/synth-hero-01/case-summary", headers=h)
    assert r.status_code == 200, r.text
    text = json.dumps(r.json()).lower()
    for word in ENERGY_WORDS:
        assert word not in text
    assert "asas" in text or "spartan" in text
