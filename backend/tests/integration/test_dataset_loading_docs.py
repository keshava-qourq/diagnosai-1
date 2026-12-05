"""Dataset loading documentation (US-040): the documented load order and its errors.

Covers POST /api/ingest/bundles, /claims and /model-scores, GET /api/ingest/runs,
POST /api/condition-pack/reload, GET /api/condition-pack/active and GET /api/worklist,
using the supplied dataset files named in the test cases.
"""

import re
import secrets
from typing import Any
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import ensure_user

PACK_NAME = "axSpA PoC pack"
HERO_FILE = "hero-bundles.json"
LOOKALIKE_FILE = "lookalike-bundles.json"
HEROES = [f"synth-hero-0{n}" for n in range(1, 7)]
LOOKALIKES = [f"synth-lookalike-{n:03d}" for n in range(1, 21)]
ALL_PATIENTS = HEROES + LOOKALIKES


def _clinician(client: TestClient, db_session: Session) -> TestClient:
    email = f"clinician-{uuid4().hex[:10]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db_session, email=email, password=pw, role="clinician")
    response = client.post("/api/auth/login", json={"email": email, "password": pw})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    client.headers["Authorization"] = f"Bearer {tok}"
    return client


def _pad(lines: list[str], line_no: int) -> None:
    while len(lines) < line_no - 1:
        lines.append("#")


def _pack(high: int = 60) -> str:
    lines = [
        f"name: {PACK_NAME}",
        "version: 1.0.0",
        "code_sets:",
        "  diagnosis:",
        "    - M45.9",
        "    - M45.0",
        "  medication:",
        "    - NSAID",
        "signals:",
        "  inflammatory_back_pain:",
        "    weight: 10",
        "  diagnosis_match:",
        "    weight: 20",
    ]
    _pad(lines, 14)
    lines.append("#")
    lines.extend(
        [
            "counter_evidence:",
            "  - name: fracture",
            "look_alikes:",
            "  - name: mechanical back pain",
            "workup:",
            "  text: Consider HLA-B27 and MRI of the sacroiliac joints",
        ]
    )
    _pad(lines, 40)
    lines.append("tiers:")
    lines.append(f"  high: {high}")
    lines.append("  moderate: 30")
    return "\n".join(lines) + "\n"


def _reload(c: TestClient, text: str) -> Any:
    return c.post("/api/condition-pack/reload", json={"content": text, "text": text})


def _bundles(c: TestClient, *keys: str) -> Any:
    return c.post("/api/ingest/bundles", json={"s3Keys": list(keys)})


def _claims(c: TestClient, key: str) -> Any:
    return c.post("/api/ingest/claims", json={"s3Key": key})


def _scores(c: TestClient, key: str) -> Any:
    return c.post("/api/ingest/model-scores", json={"s3Key": key})


def _strip_placeholders(text: str) -> str:
    return re.sub(r"<[^<>\s][^<>]*>", "", text)


def test_tc462_documented_load_order_gives_scored_worklist(
    client: TestClient, db_session: Session
) -> None:
    c = _clinician(client, db_session)

    pack = _reload(c, _pack())
    assert pack.status_code == 200, pack.text

    bundles = _bundles(c, HERO_FILE, LOOKALIKE_FILE)
    assert bundles.status_code == 200, bundles.text
    body = bundles.json()
    assert body["patientsLoaded"] == 26
    assert body["failureCount"] == 0
    assert body["failedFiles"] == []
    assert {r["patientId"] for r in body["reports"]} == set(ALL_PATIENTS)
    for report in body["reports"]:
        assert report["skipped"] == []
        assert sum(report["countsByType"].values()) > 0

    claims = _claims(c, "claims-all.csv")
    assert claims.status_code == 200, claims.text
    assert claims.json()["errors"] == []
    assert claims.json()["linesStored"] > 0
    assert set(claims.json()["patientIds"]) == set(ALL_PATIENTS)

    scores = _scores(c, "model-scores.csv")
    assert scores.status_code == 200, scores.text
    sbody = scores.json()
    assert sbody["scoresStored"] == 26
    assert sbody["modelName"]
    assert sbody["modelVersion"]
    assert sbody["patientsWithoutScore"] == []

    runs = c.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    kinds = " ".join(r["kind"].lower() for r in runs.json())
    assert "bundle" in kinds
    assert "claim" in kinds
    assert "score" in kinds
    for run in runs.json():
        assert run["failures"] == []
        assert "elapsedMs" in run

    active = c.get("/api/condition-pack/active")
    assert active.status_code == 200, active.text
    assert active.json()["name"] == PACK_NAME
    assert active.json()["version"]
    assert active.json()["checksum"]

    worklist = c.get("/api/worklist")
    assert worklist.status_code == 200, worklist.text
    rows = {row["patientId"]: row for row in worklist.json()["items"]}
    assert set(ALL_PATIENTS) <= set(rows)
    for pid in ALL_PATIENTS:
        row = rows[pid]
        assert str(row["tier"]).strip()
        dates = [v for k, v in row.items() if "scored" in k.lower()]
        assert dates and all(dates), f"{pid} has no last-scored date"
    assert str(rows["synth-hero-01"]["tier"]).strip().lower() == "high"
    assert str(rows["synth-hero-05"]["tier"]).strip().lower() == "insufficient history"


def test_tc464_seeded_account_uses_placeholder_and_returns_no_secret(client: TestClient) -> None:
    ph = "<set-at-first-login>"
    response = client.post("/api/auth/login", json={"email": "chen@example.com", "password": ph})
    assert response.status_code == 200, response.text
    tok = response.json()["token"]
    assert tok
    assert tok != ph

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {tok}"})
    assert me.status_code == 200, me.text
    body = me.json()
    assert body.get("email") == "chen@example.com"
    assert body.get("role")
    for key, value in body.items():
        if key == "passwordChangeRequired":
            assert isinstance(value, bool)
            continue
        lk = key.lower()
        for word in ("password", "hash", "api_key", "apikey", "secret", "postgres", "connection"):
            assert word not in lk, key
    lowered = me.text.lower()
    assert ph not in me.text
    for word in ("hash", "api_key", "apikey", "secret", "postgres", "connection"):
        assert word not in lowered, word


def test_tc465_run_log_has_no_real_looking_credentials(
    client: TestClient, db_session: Session
) -> None:
    c = _clinician(client, db_session)
    assert _bundles(c, HERO_FILE, LOOKALIKE_FILE).status_code == 200
    assert _claims(c, "claims-all.csv").status_code == 200
    assert _scores(c, "model-scores.csv").status_code == 200

    runs = c.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    assert runs.json()
    for run in runs.json():
        assert "elapsedMs" in run
        assert "failures" in run
    text = _strip_placeholders(runs.text).lower()
    for word in (
        "password",
        "passwd",
        "secret",
        "api_key",
        "apikey",
        "access_key",
        "accesskey",
        "postgres",
        "connection",
        "sk-ant",
        "akia",
        "://",
    ):
        assert word not in text, word


def test_tc467_malformed_bundle_resource_is_reported_and_rest_loads(
    client: TestClient, db_session: Session
) -> None:
    c = _clinician(client, db_session)

    response = _bundles(c, "hero-bundles-malformed.json")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["patientsLoaded"] >= 5
    skipped = [s for r in body["reports"] for s in r["skipped"]]
    by_id = {s["identifier"]: s for s in skipped}
    assert "obs-hero03-007" in by_id
    assert by_id["obs-hero03-007"]["reason"].strip()
    assert set(by_id) == {"obs-hero03-007"}
    assert body["failureCount"] >= 1

    runs = c.get("/api/ingest/runs")
    assert runs.status_code == 200, runs.text
    mine = [r for r in runs.json() if r["sourceFile"] == "hero-bundles-malformed.json"]
    assert mine
    assert any(f["identifier"] == "obs-hero03-007" for r in mine for f in r["failures"])


def test_tc468_bundle_load_with_no_file_is_refused(client: TestClient, db_session: Session) -> None:
    c = _clinician(client, db_session)

    before = c.get("/api/worklist")
    assert before.status_code == 200, before.text
    ids_before = {row["patientId"] for row in before.json()["items"]}

    response = c.post("/api/ingest/bundles", json={"s3Keys": []})
    assert response.status_code in (400, 404, 422), response.text
    lowered = response.text.lower()
    assert "file" in lowered or "key" in lowered

    worklist = c.get("/api/worklist")
    assert worklist.status_code == 200, worklist.text
    ids = {row["patientId"] for row in worklist.json()["items"]}
    assert ids == ids_before


def test_tc469_claims_for_unknown_patient_are_reported(
    client: TestClient, db_session: Session
) -> None:
    c = _clinician(client, db_session)
    assert _bundles(c, HERO_FILE).status_code == 200

    response = _claims(c, "claims-unmatched.csv")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["linesStored"] == 5
    assert body["patientIds"] == ["synth-hero-01"]
    assert [e["patientIdentifier"] for e in body["errors"]] == ["synth-unknown-99"]


def test_tc470_malformed_pack_is_rejected_and_old_pack_stays(
    client: TestClient, db_session: Session
) -> None:
    c = _clinician(client, db_session)
    assert _reload(c, _pack()).status_code == 200

    before = c.get("/api/condition-pack/active")
    assert before.status_code == 200, before.text
    before_body = before.json()
    assert before_body["name"] == PACK_NAME

    bad = _pack(high=150)
    assert bad.split("\n")[41] == "  high: 150"
    response = _reload(c, bad)
    assert response.status_code == 422, response.text
    lowered = response.text.lower()
    assert "42" in lowered
    assert "high" in lowered or "threshold" in lowered

    after = c.get("/api/condition-pack/active")
    assert after.status_code == 200, after.text
    after_body = after.json()
    assert after_body["name"] == before_body["name"]
    assert after_body["version"] == before_body["version"]
    assert after_body["checksum"] == before_body["checksum"]


def test_tc473_non_numeric_score_gives_documented_error(
    client: TestClient, db_session: Session
) -> None:
    c = _clinician(client, db_session)
    assert _bundles(c, HERO_FILE).status_code == 200

    response = _scores(c, "model-scores-malformed.csv")
    assert response.status_code in (200, 422), response.text
    text = response.text.lower()
    assert "synth-hero-02" in text
    assert "not a number" in text or "non-numeric" in text or "numeric" in text

    if response.status_code == 200:
        body = response.json()
        assert "synth-hero-02" in body["patientsWithoutScore"]
        assert "synth-hero-02" not in body["patientIds"]
        assert body["scoresStored"] == 5
