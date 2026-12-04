"""Unit tests for scoring driven only by the active pack (AC-019, AC-021, AC-022)."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.models import ClaimLine, Patient
from app.services import score_patient


def _text() -> str:
    return DEFAULT_PACK_PATH.read_text(encoding="utf-8")


def _patient(db: Session, codes: list[str]) -> Patient:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db.add(p)
    db.flush()
    db.add(
        ClaimLine(
            id=str(uuid4()),
            patient_id=p.id,
            claim_id="c1",
            diagnosis_codes=codes,
            procedure_codes=[],
            source_file="f",
            loaded_at=datetime(2026, 1, 1, tzinfo=UTC),
        )
    )
    db.flush()
    return p


def test_ac019_scores_with_the_pack_values_and_stamps_the_pack(db_session: Session) -> None:
    pack = parse_pack(_text())
    p = _patient(db_session, ["M45", "H20", "M79.7", "M51"])
    result = score_patient(db_session, p, pack)
    assert result["score"] == 25 + 15 - 15
    assert result["tier"] == "low"
    assert result["pack"] == {"name": "axspa", "version": "1.0.0", "checksum": pack.checksum}
    assert [x["id"] for x in result["lookAlikes"]] == ["mechanical_back_pain"]
    assert [x["id"] for x in result["counterEvidence"]] == ["fibromyalgia"]


def test_ac021_a_changed_weight_changes_the_rescored_result(db_session: Session) -> None:
    p = _patient(db_session, ["M45", "H20"])
    old = score_patient(db_session, p, parse_pack(_text()))
    new_pack = parse_pack(_text().replace("weight: 25", "weight: 50"))
    new = score_patient(db_session, p, new_pack)
    assert old["score"] == 40 and new["score"] == 65
    assert (old["tier"], new["tier"]) == ("medium", "high")
    assert new["pack"]["checksum"] != old["pack"]["checksum"]


def test_ac021_a_changed_threshold_changes_the_tier(db_session: Session) -> None:
    p = _patient(db_session, ["M45", "H20"])
    pack = parse_pack(_text().replace("medium: 30", "medium: 45"))
    assert score_patient(db_session, p, pack)["tier"] == "low"


def test_ac022_a_changed_code_in_the_pack_changes_the_matched_evidence(
    db_session: Session,
) -> None:
    p = _patient(db_session, ["H20"])
    before = score_patient(db_session, p, parse_pack(_text()))
    after = score_patient(
        db_session, p, parse_pack(_text().replace("[H20, H20.0, H20.9]", "[ZZ99]"))
    )
    assert before["signals"][0]["evidence"][0]["code"] == "H20"
    assert after["signals"] == []
