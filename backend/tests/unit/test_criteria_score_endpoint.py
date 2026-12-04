"""Unit tests for the criteria results returned by the score logic (AC-029 to AC-031)."""

from datetime import date
from uuid import uuid4

from sqlalchemy.orm import Session

from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.criteria_service import store_criteria, stored_criteria
from app.models import Patient
from app.services import score_patient


def test_ac031_score_includes_criteria_with_unknown_flags(db_session: Session) -> None:
    pack = parse_pack(DEFAULT_PACK_PATH.read_text(encoding="utf-8"))
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db_session.add(p)
    db_session.flush()
    result = score_patient(db_session, p, pack, date(2023, 6, 30))
    criteria = result["criteriaResults"]
    assert criteria["asasEntry"]["status"] == "unknown"
    assert all(f["status"] == "unknown" for f in criteria["asasFlags"])


def test_ac030_stored_criteria_replace_the_previous_ones(db_session: Session) -> None:
    pack = parse_pack(DEFAULT_PACK_PATH.read_text(encoding="utf-8"))
    p = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db_session.add(p)
    db_session.flush()
    store_criteria(db_session, p, pack, None, {"v": 1})
    store_criteria(db_session, p, pack, None, {"v": 2})
    assert stored_criteria(db_session, p, pack) == {"v": 2}
