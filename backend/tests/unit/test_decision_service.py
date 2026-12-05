"""Unit tests for the decision service."""

import secrets
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.auth import CLINICIAN_ROLE, ensure_user, find_user
from app.decision_service import (
    ReasonRequired,
    export_decisions,
    patient_decisions,
    record_decision,
)
from app.models import Patient
from app.schemas import DecisionCreateRequest


def _setup(db: Session):
    patient = Patient(id=str(uuid4()), dataset_patient_id=f"P-{uuid4().hex[:8]}")
    db.add(patient)
    email = f"d-{uuid4().hex[:8]}@example.com"
    pw = secrets.token_urlsafe(16)
    ensure_user(db, email=email, password=pw, role=CLINICIAN_ROLE)
    user = find_user(db, email)
    db.flush()
    return patient, user


def test_ac107_stores_context(db_session: Session) -> None:
    patient, user = _setup(db_session)
    out = record_decision(
        db_session,
        patient,
        user,
        DecisionCreateRequest(decision="agree", reason=" ok "),
        "High",
        "v1",
    )
    assert out.reason == "ok"
    assert out.author_id == user.id
    assert out.tier_shown == "High"
    assert out.pack_version == "v1"


def test_ac108_blank_reason_rejected(db_session: Session) -> None:
    patient, user = _setup(db_session)
    for choice in ("disagree", "need_more_info"):
        with pytest.raises(ReasonRequired):
            record_decision(
                db_session,
                patient,
                user,
                DecisionCreateRequest(decision=choice, reason="  "),
                "Low",
                "v1",
            )
    out = record_decision(
        db_session, patient, user, DecisionCreateRequest(decision="agree"), "Low", "v1"
    )
    assert out.reason is None


def test_ac109_history_is_kept(db_session: Session) -> None:
    patient, user = _setup(db_session)
    record_decision(
        db_session,
        patient,
        user,
        DecisionCreateRequest(decision="need_more_info", reason="mri"),
        "High",
        "v1",
    )
    record_decision(
        db_session, patient, user, DecisionCreateRequest(decision="agree"), "High", "v1"
    )
    history = patient_decisions(db_session, patient)
    assert [d.decision for d in history] == ["need_more_info", "agree"]
    assert history[0].reason == "mri"


def test_ac110_export_lists_all(db_session: Session) -> None:
    patient, user = _setup(db_session)
    record_decision(
        db_session,
        patient,
        user,
        DecisionCreateRequest(decision="disagree", reason="no"),
        "Low",
        "v2",
    )
    exported = export_decisions(db_session)
    mine = [d for d in exported.decisions if d.patient_id == patient.dataset_patient_id]
    assert len(mine) == 1
    assert mine[0].pack_version == "v2"
    assert exported.count == len(exported.decisions)
