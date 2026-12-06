"""Replay a patient's history: the earliest date each tier would first have been reached.

The engine scores the patient as of every date a record, claim or intake answer carries, oldest
first, using only data dated on or before that date. Scoring is deterministic, so the same
history always gives the same replay.
"""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.case_summary_models import DOMAIN_ASSUMPTION
from app.condition_pack.schema import Pack
from app.models import FhirResource, Patient
from app.schemas import DetectedSignal, ReplayResponse, ReplayTier, UnconnectedFact
from app.services import SYNTHETIC_LABEL, patient_items, score_patient
from app.signals.base import load_evidence

MODERATE = "Moderate"
HIGH = "High"


def history_dates(session: Session, patient: Patient) -> list[date]:
    """Every distinct date in the history, oldest first."""
    evidence = load_evidence(session, patient, None)
    days = {i.date for i in (*evidence.records, *evidence.claims, *evidence.answers) if i.date}
    return sorted(days)


def simulated_diagnosis_date(session: Session, patient: Patient) -> date | None:
    """The simulated diagnosis date the dataset carries on the Patient resource, if any."""
    resource = session.scalars(
        select(FhirResource).where(
            FhirResource.patient_id == patient.id, FhirResource.resource_type == "Patient"
        )
    ).first()
    if resource is None:
        return None
    raw = resource.resource or {}
    value = raw.get("simulatedDiagnosisDate")
    for ext in raw.get("extension", []) or []:
        if isinstance(ext, dict) and str(ext.get("url", "")).endswith("simulatedDiagnosisDate"):
            value = ext.get("valueDate") or ext.get("valueString")
    try:
        return date.fromisoformat(str(value)[:10]) if value else None
    except ValueError:
        return None


def _tier(name: str, day: date | None, evidence: list[DetectedSignal]) -> ReplayTier:
    if day is None:
        return ReplayTier(
            tier=name,
            reached=False,
            statement=f"{name} was never reached in this history.",
        )
    return ReplayTier(
        tier=name,
        reached=True,
        date=day.isoformat(),
        evidence=evidence,
        statement=f"{name} would first have been reached on {day.isoformat()}.",
    )


def replay_patient(session: Session, patient: Patient, pack: Pack | None) -> ReplayResponse:
    first: dict[str, tuple[date, list[DetectedSignal]]] = {}
    if pack is not None:
        for day in history_dates(session, patient):
            result = score_patient(session, patient, pack, day)
            tier = result["tier"]
            reached = []
            if tier == "high":
                reached = [HIGH, MODERATE]
            elif tier == pack.medium_label:
                reached = [MODERATE]
            signals = result["detectedSignals"]
            for name in reached:
                if name not in first and isinstance(signals, list):
                    first[name] = (day, signals)
            if HIGH in first:
                break
    tiers = [_tier(name, *(first.get(name) or (None, []))) for name in (MODERATE, HIGH)]
    qualifying = min((d for d, _ in first.values()), default=None)
    diagnosis = simulated_diagnosis_date(session, patient)
    lead: int | None = None
    if diagnosis is None:
        statement = "No lead time can be given: there is no simulated diagnosis date."
    elif qualifying is None:
        statement = "No lead time can be given: no tier was reached."
    else:
        lead = (diagnosis - qualifying).days
        statement = (
            f"The earliest qualifying tier date {qualifying.isoformat()} is {lead} days "
            f"before the simulated diagnosis date {diagnosis.isoformat()}."
        )
    facts: list[UnconnectedFact] = []
    if qualifying is not None:
        earliest = min(first.values(), key=lambda v: v[0])[1]
        for signal in earliest:
            facts.append(
                UnconnectedFact(
                    description=signal.name,
                    date=signal.date,
                    source_links=list(signal.source_links),
                )
            )
    return ReplayResponse(
        label=SYNTHETIC_LABEL,
        domain_assumption=DOMAIN_ASSUMPTION,
        patient_id=patient.dataset_patient_id,
        steps=[dict(i) for i in patient_items(session, patient)],
        earliest_tiers=tiers,
        earliest_qualifying_date=qualifying.isoformat() if qualifying else None,
        simulated_diagnosis_date=diagnosis.isoformat() if diagnosis else None,
        lead_time_days=lead,
        lead_time_statement=statement,
        unconnected_facts=facts,
    )
