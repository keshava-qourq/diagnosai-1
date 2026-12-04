"""Clinician views: worklist, case summary, timeline, decisions, outcomes, packet, evaluation.

Every route here is guarded by a role dependency that runs before any data is read, so a
role that is not allowed gets a refusal with no data in it. The odyssey replay is open to
the demo viewer as well as the clinician.
"""

import hashlib
import secrets
from datetime import UTC, date, datetime, timedelta
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors
from app.access import case_user
from app.api_model import ApiModel
from app.auth import clinician_user, replay_user
from app.condition_pack import registry
from app.condition_pack.schema import Pack, PackError
from app.criteria_service import store_criteria, stored_criteria
from app.database import get_db
from app.demo_dataset import ensure_demo_patient
from app.evidence_service import (
    attach_source_refs,
    evidence_link_evaluation,
    evidence_payload,
    patient_evidence,
    store_evidence,
)
from app.imaging_extraction import patient_findings
from app.models import Decision, EvaluationRun, Outcome, Patient, ReferralPacket, User
from app.replay_service import replay_patient
from app.schemas import ReplayResponse, ScoreResponse
from app.services import (
    INSUFFICIENT_TIER,
    SYNTHETIC_LABEL,
    find_patient,
    missing_inputs,
    patient_codes,
    patient_items,
    score_patient,
)

router = APIRouter(prefix="/api", tags=["Clinical"])

PACKET_LIFETIME = timedelta(hours=24)


class DecisionRequest(ApiModel):
    decision: str


class OutcomeRequest(ApiModel):
    outcome: str


class EvaluationStartRequest(ApiModel):
    threshold: float


class ScoreRequest(ApiModel):
    as_of: str | None = None
    as_of_date: str | None = None


def _active_pack(session: Session) -> Pack | None:
    """The pack in force; the shipped pack is loaded first when none has been loaded yet."""
    pack = registry.active_pack()
    if pack is None:
        try:
            pack, _ = registry.reload_pack(session)
        except (FileNotFoundError, PackError):
            return None
    return pack


def _patient_or_404(session: Session, patient_id: str) -> Patient:
    # A demonstration patient's history is put in place once, also when a loaded bundle
    # created the patient first; other patients are left alone.
    ensure_demo_patient(session, patient_id)
    patient = find_patient(session, patient_id)
    if patient is None:
        raise HTTPException(errors.PATIENT_NOT_FOUND.status, errors.PATIENT_NOT_FOUND.message)
    return patient


def _require_text(value: str) -> str:
    cleaned = value.strip()
    if not cleaned or len(cleaned) > 100:
        raise HTTPException(422, "A value of 1 to 100 characters is required.")
    return cleaned


@router.get("/worklist")
def worklist(
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    """The patients awaiting review."""
    patients = session.scalars(select(Patient).order_by(Patient.dataset_patient_id)).all()
    pack = _active_pack(session)
    return {
        "label": SYNTHETIC_LABEL,
        "items": [
            {
                "patientId": p.dataset_patient_id,
                "patientName": p.display_name,
                "itemCount": len(patient_items(session, p)),
                "tier": score_patient(session, p, pack)["tier"] if pack else None,
            }
            for p in patients
        ],
    }


@router.post(
    "/patients/{patient_id}/score",
    response_model=ScoreResponse,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.PATIENT_NOT_FOUND.message},
        422: {"description": errors.AS_OF_DATE_INVALID.message},
    },
)
def score(
    patient_id: str,
    _user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
    body: ScoreRequest | None = None,
) -> ScoreResponse:
    """Score the patient with the active pack and any imported model score."""
    patient = _patient_or_404(session, patient_id)
    pack = _active_pack(session)
    if pack is None:
        raise HTTPException(
            errors.NO_ACTIVE_CONDITION_PACK.status, errors.NO_ACTIVE_CONDITION_PACK.message
        )
    raw_date = body.as_of_date or body.as_of if body else None
    as_of = None
    if raw_date:
        try:
            as_of = date.fromisoformat(raw_date[:10])
        except ValueError:
            raise HTTPException(
                errors.AS_OF_DATE_INVALID.status, errors.AS_OF_DATE_INVALID.message
            ) from None
    result = score_patient(session, patient, pack, as_of)
    attach_source_refs(session, patient, result)
    signals = result["detectedSignals"]
    store_evidence(session, patient, signals if isinstance(signals, list) else [], as_of)
    criteria = result["criteriaResults"]
    store_criteria(session, patient, pack, as_of, criteria if isinstance(criteria, dict) else {})
    session.commit()
    return ScoreResponse.model_validate({"patientId": patient.dataset_patient_id, **result})


@router.get("/patients/{patient_id}/case-summary")
def case_summary(
    patient_id: str,
    _user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    patient = _patient_or_404(session, patient_id)
    items = patient_items(session, patient)
    counts: dict[str, int] = {}
    for item in items:
        counts[str(item["resourceType"])] = counts.get(str(item["resourceType"]), 0) + 1
    pack = _active_pack(session)
    # The evidence list comes first: each item carries a source reference and its date.
    evidence = evidence_payload(patient_evidence(session, patient))
    findings = patient_findings(session, patient)
    session.commit()
    result = score_patient(session, patient, pack) if pack else None
    if result is not None and pack is not None:
        attach_source_refs(session, patient, result)
        # The criteria follow the last scoring's as-of date, like the stored evidence.
        stored = stored_criteria(session, patient, pack)
        if stored is not None:
            result["criteriaResults"] = stored
    return {
        "evidenceItems": evidence,
        "imagingFindings": [
            {
                "sentence": f.sentence,
                "date": f.report_date.isoformat() if f.report_date else None,
                "modality": f.modality,
                "phrase": f.phrase,
                "sourceType": "finding",
                "sourceRefId": f.id,
                "sourceLinks": [{"tag": "Record", "sourceType": "finding", "sourceRefId": f.id}],
            }
            for f in findings
        ],
        "label": SYNTHETIC_LABEL,
        "patientId": patient.dataset_patient_id,
        "patientName": patient.display_name,
        "countsByType": counts,
        "items": items,
        "result": result,
    }


@router.get("/patients/{patient_id}/timeline")
def timeline(
    patient_id: str,
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    patient = _patient_or_404(session, patient_id)
    return {
        "label": SYNTHETIC_LABEL,
        "patientId": patient.dataset_patient_id,
        "items": patient_items(session, patient),
    }


@router.get(
    "/patients/{patient_id}/replay",
    response_model=ReplayResponse,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.PATIENT_NOT_FOUND.message},
    },
)
def replay(
    patient_id: str,
    _user: Annotated[User, Depends(replay_user)],
    session: Annotated[Session, Depends(get_db)],
) -> ReplayResponse:
    patient = _patient_or_404(session, patient_id)
    return replay_patient(session, patient, _active_pack(session))


@router.post("/patients/{patient_id}/decisions", status_code=201)
def record_decision(
    patient_id: str,
    body: DecisionRequest,
    user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    patient = _patient_or_404(session, patient_id)
    row = Decision(
        id=str(uuid4()),
        patient_id=patient.id,
        decision=_require_text(body.decision),
        recorded_by=user.id,
        recorded_at=datetime.now(UTC),
    )
    session.add(row)
    session.commit()
    return {"decisionId": row.id, "patientId": patient.dataset_patient_id, "decision": row.decision}


@router.post("/patients/{patient_id}/outcomes", status_code=201)
def record_outcome(
    patient_id: str,
    body: OutcomeRequest,
    user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    patient = _patient_or_404(session, patient_id)
    row = Outcome(
        id=str(uuid4()),
        patient_id=patient.id,
        outcome=_require_text(body.outcome),
        recorded_by=user.id,
        recorded_at=datetime.now(UTC),
    )
    session.add(row)
    session.commit()
    return {"outcomeId": row.id, "patientId": patient.dataset_patient_id, "outcome": row.outcome}


@router.post("/patients/{patient_id}/referral-packet", status_code=201)
def create_referral_packet(
    patient_id: str,
    user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, str]:
    patient = _patient_or_404(session, patient_id)
    token = secrets.token_urlsafe(32)
    now = datetime.now(UTC)
    row = ReferralPacket(
        id=str(uuid4()),
        patient_id=patient.id,
        token_hash=hashlib.sha256(token.encode()).hexdigest(),
        created_by=user.id,
        created_at=now,
        expires_at=now + PACKET_LIFETIME,
    )
    session.add(row)
    session.commit()
    return {
        "packetId": row.id,
        "url": f"/api/referral-packets/{token}",
        "expiresAt": row.expires_at.isoformat(),
    }


@router.get("/referral-packets/{token}")
def open_referral_packet(
    token: str, session: Annotated[Session, Depends(get_db)]
) -> dict[str, object]:
    """The packet behind a time-limited link; an unknown or expired token reveals nothing."""
    row = session.scalar(
        select(ReferralPacket).where(
            ReferralPacket.token_hash == hashlib.sha256(token.encode()).hexdigest()
        )
    )
    if row is None or row.expires_at <= datetime.now(UTC):
        raise HTTPException(errors.LINK_NO_LONGER_VALID.status, errors.LINK_NO_LONGER_VALID.message)
    patient = session.get(Patient, row.patient_id)
    if patient is None:
        raise HTTPException(errors.LINK_NO_LONGER_VALID.status, errors.LINK_NO_LONGER_VALID.message)
    return {
        "label": SYNTHETIC_LABEL,
        "patientId": patient.dataset_patient_id,
        "items": patient_items(session, patient),
    }


@router.get("/decisions/export")
def export_decisions(
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    rows = session.execute(
        select(Decision, Patient)
        .join(Patient, Patient.id == Decision.patient_id)
        .order_by(Decision.recorded_at)
    ).all()
    return {
        "label": SYNTHETIC_LABEL,
        "decisions": [
            {
                "decisionId": d.id,
                "patientId": p.dataset_patient_id,
                "decision": d.decision,
                "recordedAt": d.recorded_at.isoformat(),
            }
            for d, p in rows
        ],
    }


def _run_body(run: EvaluationRun) -> dict[str, object]:
    return {
        "runId": run.id,
        "threshold": run.threshold,
        "status": run.status,
        "createdAt": run.created_at.isoformat(),
        **run.result,
    }


def _thin(session: Session, dataset_id: str, pack: Pack | None) -> bool:
    """Whether the patient's reachable history is below the pack's sufficiency threshold."""
    patient = find_patient(session, dataset_id)
    if patient is None or pack is None:
        return False
    return bool(missing_inputs(session, patient, pack, None, patient_codes(session, patient), []))


@router.post("/evaluation/runs", status_code=202)
def start_evaluation(
    body: EvaluationStartRequest,
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    """Accept an evaluation run and return its identifier; its result is read from the run."""
    pack = _active_pack(session)
    tiers = {
        p.dataset_patient_id: score_patient(session, p, pack)["tier"]
        for p in session.scalars(select(Patient).order_by(Patient.dataset_patient_id))
        if pack
    }
    thin = [pid for pid, _ in tiers.items() if _thin(session, pid, pack)] if pack else []
    run = EvaluationRun(
        id=f"E-{secrets.token_hex(4)}",
        threshold=body.threshold,
        status="complete",
        result={
            "evidenceLinkCompleteness": evidence_link_evaluation(session),
            "insufficientHistory": {
                "patients": thin,
                "coverage": (
                    100.0 * sum(tiers[p] == INSUFFICIENT_TIER for p in thin) / len(thin)
                    if thin
                    else 100.0
                ),
                "atLow": [p for p in thin if tiers[p] == "low"],
            },
        },
        created_at=datetime.now(UTC),
    )
    session.add(run)
    session.commit()
    return {"runId": run.id, "threshold": body.threshold, "status": "queued"}


@router.get("/evaluation/runs/{run_id}")
def read_evaluation(
    run_id: str,
    _user: Annotated[User, Depends(clinician_user)],
    session: Annotated[Session, Depends(get_db)],
) -> dict[str, object]:
    run = session.get(EvaluationRun, run_id)
    if run is None:
        raise HTTPException(404, "No evaluation run was found for this identifier.")
    return _run_body(run)
