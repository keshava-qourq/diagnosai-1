"""Condition pack API (US-007): reload and active endpoints, and their effect on scoring.

Covers a valid pack (AC-019), rejected packs that leave the old one in force (AC-020),
a changed threshold or weight changing a re-score (AC-021) and a changed code changing the
matched evidence (AC-022).
"""

import json
from typing import Any

from fastapi.testclient import TestClient

AS_OF = "2024-06-30"
PACK_NAME = "axSpA PoC pack"


def _pad(lines: list[str], line_no: int) -> None:
    """Fill with comment lines so that the next appended line is line `line_no`."""
    while len(lines) < line_no - 1:
        lines.append("#")


def _pack(
    version: str = "1.0.0",
    *,
    back_pain_weight: int = 10,
    high: int | None = 60,
    moderate: int = 30,
    dx_code: str = "M45.9",
    unknown_field: bool = False,
) -> str:
    lines = [
        f"name: {PACK_NAME}",
        f"version: {version}",
        "code_sets:",
        "  diagnosis:",
        f"    - {dx_code}",
        "    - M45.0",
        "  medication:",
        "    - NSAID",
        "signals:",
        "  inflammatory_back_pain:",
        f"    weight: {back_pain_weight}",
        "  diagnosis_match:",
        "    weight: 20",
    ]
    _pad(lines, 14)
    lines.append("colour_theme: dark" if unknown_field else "#")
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
    _pad(lines, 28)
    lines.append("tiers:")
    if high is not None:
        lines.append(f"  high: {high}")
    _pad(lines, 31)
    lines.append(f"  moderate: {moderate}")
    return "\n".join(lines) + "\n"


def _reload(c: TestClient, text: str) -> Any:
    return c.post("/api/condition-pack/reload", json={"content": text, "text": text})


def _load_ok(c: TestClient, text: str) -> dict[str, Any]:
    response = _reload(c, text)
    assert response.status_code == 200, response.text
    return response.json()


def _active(c: TestClient) -> dict[str, Any]:
    response = c.get("/api/condition-pack/active")
    assert response.status_code == 200, response.text
    return response.json()


def _score(c: TestClient, patient_id: str) -> dict[str, Any]:
    response = c.post(f"/api/patients/{patient_id}/score", json={"asOf": AS_OF})
    assert response.status_code in (200, 201), response.text
    return response.json()


def _summary(c: TestClient, patient_id: str) -> dict[str, Any]:
    response = c.get(f"/api/patients/{patient_id}/case-summary", params={"asOf": AS_OF})
    assert response.status_code == 200, response.text
    return response.json()


def _find(data: Any, *keys: str) -> Any:
    """First value found under any of `keys`, searching nested objects and lists."""
    if isinstance(data, dict):
        for key in keys:
            if key in data:
                return data[key]
        for value in data.values():
            found = _find(value, *keys)
            if found is not None:
                return found
    elif isinstance(data, list):
        for value in data:
            found = _find(value, *keys)
            if found is not None:
                return found
    return None


def _shows_pack(data: dict[str, Any], version: str) -> None:
    pack = _find(data, "pack")
    version_seen = _find(data, "packVersion", "pack_version")
    if version_seen is None and isinstance(pack, dict):
        version_seen = pack.get("version")
        assert pack.get("name") == PACK_NAME
    assert str(version_seen) == version
    name_seen = _find(data, "packName", "pack_name")
    if name_seen is not None:
        assert name_seen == PACK_NAME


def _tier(data: dict[str, Any]) -> str:
    return str(_find(data, "tier")).lower()


def _assert_rejected(c: TestClient, text: str, *needles: str) -> None:
    before = _active(c)
    response = _reload(c, text)
    assert response.status_code == 422, response.text
    body = response.text.lower()
    for needle in needles:
        assert needle.lower() in body, response.text
    after = _active(c)
    assert after["name"] == PACK_NAME
    assert after["version"] == "1.0.0"
    assert after["checksum"] == before["checksum"]


def test_tc100_valid_pack_loads_and_shows_on_case_summary(auth_client: TestClient) -> None:
    loaded = _load_ok(auth_client, _pack("1.0.0"))
    assert loaded["name"] == PACK_NAME
    assert loaded["version"] == "1.0.0"

    active = _active(auth_client)
    assert active["name"] == PACK_NAME
    assert active["version"] == "1.0.0"
    assert active["checksum"]

    scored = _score(auth_client, "P-1001")
    assert str(_find(scored, "packVersion", "pack_version")) == "1.0.0"

    _shows_pack(_summary(auth_client, "P-1001"), "1.0.0")


def test_tc103_unknown_field_is_rejected_and_old_pack_stays(auth_client: TestClient) -> None:
    _load_ok(auth_client, _pack("1.0.0"))
    _assert_rejected(auth_client, _pack("1.1.0", unknown_field=True), "colour_theme", "14")


def test_tc104_missing_required_field_is_rejected_and_old_pack_stays(
    auth_client: TestClient,
) -> None:
    _load_ok(auth_client, _pack("1.0.0"))
    _assert_rejected(auth_client, _pack("1.1.0", high=None), "high", "28")


def test_tc105_out_of_range_threshold_is_rejected_and_old_pack_stays(
    auth_client: TestClient,
) -> None:
    _load_ok(auth_client, _pack("1.0.0"))
    _assert_rejected(auth_client, _pack("1.1.0", moderate=-5), "moderate", "31")


def test_tc107_changed_tier_threshold_changes_rescored_tier(auth_client: TestClient) -> None:
    _load_ok(auth_client, _pack("1.0.0"))
    _score(auth_client, "P-1001")
    before = _summary(auth_client, "P-1001")
    assert _tier(before) == "moderate"
    _shows_pack(before, "1.0.0")

    _load_ok(auth_client, _pack("1.1.0", high=30))
    _score(auth_client, "P-1001")
    after = _summary(auth_client, "P-1001")
    assert _tier(after) == "high"
    _shows_pack(after, "1.1.0")


def test_tc108_changed_weight_changes_rescored_score(auth_client: TestClient) -> None:
    _load_ok(auth_client, _pack("1.0.0"))
    _score(auth_client, "P-1002")
    before = _summary(auth_client, "P-1002")
    assert _find(before, "score") == 50
    assert _tier(before) == "moderate"
    _shows_pack(before, "1.0.0")

    _load_ok(auth_client, _pack("1.2.0", back_pain_weight=25))
    _score(auth_client, "P-1002")
    after = _summary(auth_client, "P-1002")
    assert _find(after, "score") == 65
    assert _tier(after) == "high"
    _shows_pack(after, "1.2.0")


def test_tc110_changed_code_changes_matched_evidence(auth_client: TestClient) -> None:
    _load_ok(auth_client, _pack("1.0.0"))
    _score(auth_client, "P-1004")
    before = _summary(auth_client, "P-1004")
    evidence = json.dumps(_find(before, "topEvidence", "evidence", "top_evidence"))
    assert "M45.9" in evidence
    assert "2023-05-12" in evidence

    _load_ok(auth_client, _pack("1.3.0", dx_code="M46.1"))
    _score(auth_client, "P-1004")
    after = _summary(auth_client, "P-1004")
    evidence_after = json.dumps(_find(after, "topEvidence", "evidence", "top_evidence"))
    assert "M45.9" not in evidence_after
    _shows_pack(after, "1.3.0")
