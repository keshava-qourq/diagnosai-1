"""Unit tests for combining the imported model score with the rules result (AC-037, AC-038)."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.models import ClaimLine, ModelScore, Patient
from app.services import score_patient


def _patient(db: Session, codes: list[str], model: float | None) -> Patient:
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db.add(p)
    db.flush()
    now = datetime(2026, 1, 1, tzinfo=UTC)
    db.add(
        ClaimLine(
            id=str(uuid4()),
            patient_id=p.id,
            diagnosis_codes=codes,
            procedure_codes=[],
            source_file="f",
            loaded_at=now,
        )
    )
    if model is not None:
        db.add(
            ModelScore(
                id=str(uuid4()),
                patient_id=p.id,
                model_name="gbt",
                model_version="1",
                score=model,
                source_file="s",
                loaded_at=now,
            )
        )
    db.flush()
    return p


def _pack():
    return parse_pack(DEFAULT_PACK_PATH.read_text(encoding="utf-8"))


def test_ac037_summary_shows_rules_model_and_combination_rule(db_session: Session) -> None:
    p = _patient(db_session, ["M45", "H20"], 1.0)
    result = score_patient(db_session, p, _pack())
    assert result["rulesScore"] == 40
    assert result["modelScore"] == {"score": 1.0, "modelName": "gbt", "modelVersion": "1"}
    assert result["score"] == round(40 * 0.6 + 100 * 0.4)
    assert result["tier"] == "high"
    assert "axspa" in result["combination"]["rule"]


def test_ac038_without_a_model_score_the_rules_alone_give_the_tier(db_session: Session) -> None:
    p = _patient(db_session, ["M45", "H20"], None)
    result = score_patient(db_session, p, _pack())
    assert result["score"] == 40
    assert result["tier"] == "medium"
    assert result["modelScore"] is None
    assert "No model score was available" in result["combination"]["note"]
