"""Unit tests for the replay and lead time (AC-045, AC-046)."""

from sqlalchemy.orm import Session

from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.demo_dataset import ensure_demo_patient
from app.replay_service import replay_patient
from app.services import find_patient


def _replay(db: Session, ref: str):
    ensure_demo_patient(db, ref)
    patient = find_patient(db, ref)
    pack = parse_pack(DEFAULT_PACK_PATH.read_text(encoding="utf-8"))
    return replay_patient(db, patient, pack)


def test_ac045_earliest_date_of_each_tier_with_its_evidence(db_session: Session) -> None:
    result = _replay(db_session, "synth-hero-01")
    moderate, high = result.earliest_tiers
    assert moderate.date == "2020-09-14"
    assert high.date == "2021-03-03"
    assert all(i.date <= "2020-09-14" for s in moderate.evidence for i in s.items if i.date)


def test_ac045_a_tier_never_reached_has_no_date(db_session: Session) -> None:
    result = _replay(db_session, "synth-hero-02")
    moderate, high = result.earliest_tiers
    assert moderate.date == "2021-10-02"
    assert high.reached is False
    assert high.date is None


def test_ac046_lead_time_is_the_gap_to_the_diagnosis_date(db_session: Session) -> None:
    result = _replay(db_session, "synth-hero-01")
    assert result.simulated_diagnosis_date == "2023-06-10"
    assert result.lead_time_days == 999


def test_ac046_no_lead_time_without_a_diagnosis_date(db_session: Session) -> None:
    result = _replay(db_session, "synth-hero-02")
    assert result.lead_time_days is None
    assert "no simulated diagnosis date" in result.lead_time_statement
