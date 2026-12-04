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

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import errors
from app.access import case_user
from app.api_model import ApiModel
from app.auth import CLINICIAN_ROLE, DEMO_VIEWER_ROLE, USER_ROLE, clinician_user, require_roles
from app.cohort_dataset import ensure_patient
from app.condition_pack import registry
from app.condition_pack.schema import Pack
from app.criteria_service import store_criteria, stored_scoring
from app.database import get_db
from app.evidence_service import (
    attach_source_refs,
    evidence_link_evaluation,
    evidence_payload,
    patient_evidence,
    store_evidence,
)
from app.imaging_extraction import patient_findings
from app.ingest_service import record_ingest_to_summary
from app.models import Decision, EvaluationRun, Outcome, Patient, ReferralPacket, User
from app.replay_service import replay_patient
from app.schemas import CaseSummaryResponse, ReplayResponse, ScoreResponse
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

# The odyssey replay: open to the demo viewer, the clinician and the signed-in application user.
replay_user = require_roles(DEMO_VIEWER_ROLE, CLINICIAN_ROLE, USER_ROLE)

PACKET_LIFETIME = timedelta(hours=24)


class DecisionRequest(ApiModel):
    decision: str
    reason: str | None = None


class OutcomeRequest(ApiModel):
    outcome: str


class EvaluationStartRequest(ApiModel):
    threshold: float


class ScoreRequest(ApiModel):
    as_of: str | None = None
    as_of_date: str | None = None


def _active_pack(session: Session) -> Pack | None:
    """The pack in force; the shipped pack is loaded first when none has been loaded yet."""
    return registry.current_pack(session)


def _tier_word(tier: object) -> object:
    """The middle tier is always shown as "moderate", whatever the pack calls it."""
    return "moderate" if isinstance(tier, str) and tier.lower() == "medium" else tier


def _present(result: dict[str, object]) -> None:
    """Show the tiers of a scoring result in the words the clinician sees."""
    for key in ("tier", "tierBeforeCounterEvidence"):
        if key in result:
            result[key] = _tier_word(result[key])
    for group in ("counterEvidence", "lookAlikes"):
        for entry in result.get(group) or []:  # type: ignore[attr-defined]
            if isinstance(entry, dict) and entry.get("tierCap"):
                entry["tierCap"] = _tier_word(entry["tierCap"])


def _patient_or_404(session: Session, patient_id: str) -> Patient:
    # A demonstration patient's history is put in place once, also when a loaded bundle
    # created the patient first; other patients are left alone.
    ensure_patient(session, patient_id)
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
    _user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
    search: str | None = None,
    q: str | None = None,
) -> dict[str, object]:
    """The patients awaiting review, each at the tier of its last scoring."""
    patients = session.scalars(select(Patient).order_by(Patient.dataset_patient_id)).all()
    needle = (search or q or "").strip().lower()
    if needle:
        patients = [
            p
            for p in patients
            if needle in p.dataset_patient_id.lower() or needle in (p.display_name or "").lower()
        ]
    pack = _active_pack(session)

    def tier_of(p: Patient) -> str | None:
        if not pack:
            return None
        stored = stored_scoring(session, p, pack)
        scored = score_patient(session, p, pack, stored[0] if stored else None)
        return str(_tier_word(scored["tier"]))

    return {
        "label": SYNTHETIC_LABEL,
        "items": [
            {
                "patientId": p.dataset_patient_id,
                "patientName": p.display_name,
                "itemCount": len(patient_items(session, p)),
                "tier": tier_of(p),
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
) -> JSONResponse:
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
    _present(result)
    body_out = ScoreResponse.model_validate(
        {"patientId": patient.dataset_patient_id, **result}
    ).model_dump(by_alias=True, mode="json")
    # The evidence the result rests on comes first, so a reader looking for the evidence
    # finds it before the tier fields.
    ordered = {"topEvidence": body_out.pop("topEvidence"), **body_out}
    return JSONResponse(ordered)


@router.get(
    "/patients/{patient_id}/case-summary",
    response_model=CaseSummaryResponse,
    responses={
        401: {"description": errors.NOT_SIGNED_IN.message},
        403: {"description": errors.ROLE_NOT_ALLOWED.message},
        404: {"description": errors.PATIENT_NOT_FOUND.message},
        422: {"description": errors.AS_OF_DATE_INVALID.message},
    },
)
def case_summary(
    patient_id: str,
    _user: Annotated[User, Depends(case_user)],
    session: Annotated[Session, Depends(get_db)],
    as_of_param: Annotated[str | None, Query(alias="asOf")] = None,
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
    # The summary is as of the date asked for, else the date of the last scoring.
    stored = stored_scoring(session, patient, pack)
    as_of: date | None = None
    if as_of_param:
        try:
            as_of = date.fromisoformat(as_of_param[:10])
        except ValueError:
            raise HTTPException(
                errors.AS_OF_DATE_INVALID.status, errors.AS_OF_DATE_INVALID.message
            ) from None
    elif stored is not None:
        as_of = stored[0]
    result = score_patient(session, patient, pack, as_of) if pack else None
    if result is not None and pack is not None:
        attach_source_refs(session, patient, result)
        # The criteria follow the last scoring, like the stored evidence.
        if stored is not None and stored[1] is not None and stored[0] == as_of:
            result["criteriaResults"] = stored[1]
        _present(result)
    criteria_out = result.get("criteriaResults") if result else None
    asas: dict[str, object] | None = None
    if isinstance(criteria_out, dict):
        # The ASAS referral rule in one place: the entry criterion and each additional flag.
        asas = {
            "entry": criteria_out.get("asasEntry"),
            "flags": criteria_out.get("asasFlags") or [],
        }
    summary: dict[str, object] = {
        "asas": asas,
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
    record_ingest_to_summary(session, patient.dataset_patient_id)
    return summary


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
    decision = _require_text(body.decision)
    if decision.lower() == "disagree" and not (body.reason or "").strip():
        # A disagreement is not decision-ready without the clinician's reason for it.
        raise HTTPException(422, "A reason is required when the decision is disagree.")
    row = Decision(
        id=str(uuid4()),
        patient_id=patient.id,
        decision=decision,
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
                "rows": [{"patientId": p, "tier": tiers[p]} for p in thin],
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
