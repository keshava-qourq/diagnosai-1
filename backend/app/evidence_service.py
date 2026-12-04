"""Evidence items of scored patients and the evidence-link completeness of the cohort (AC-048, AC-049).

An evidence item is one source (record, claim line or intake answer) that supports one detected
signal. Scoring a patient stores its items; the evaluation reads them back and checks that each
still resolves to a dated source.
"""

from datetime import UTC, date, datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ClaimLine, EvidenceItem, FhirResource, Patient
from app.schemas import DetectedSignal
from app.signals.engine import detect_signals
from app.source_service import SOURCE_TYPES, resolve_source
from app.timeline_service import SOURCE_TAGS

TARGET_PERCENT = 100.0


def rows_from_signals(
    patient: Patient, signals: list[DetectedSignal], as_of: date | None, scored_at: datetime
) -> list[EvidenceItem]:
    """One evidence item per source that contributes to a detected signal (not stored)."""
    rows: list[EvidenceItem] = []
    for signal in signals:
        for item in signal.items:
            rows.append(
                EvidenceItem(
                    id=str(uuid4()),
                    patient_id=patient.id,
                    signal_key=signal.key,
                    signal_name=signal.name,
                    source_type=item.source_type,
                    source_ref_id=item.source_ref_id,
                    source_date=date.fromisoformat(item.date) if item.date else None,
                    description=item.description,
                    code=item.code,
                    as_of=as_of,
                    scored_at=scored_at,
                )
            )
    return rows


def _ordered(rows: list[EvidenceItem]) -> list[EvidenceItem]:
    return sorted(
        rows,
        key=lambda r: (r.signal_key, r.source_date is None, r.source_date or date.min, r.id),
    )


def store_evidence(
    session: Session, patient: Patient, signals: list[DetectedSignal], as_of: date | None
) -> list[EvidenceItem]:
    """Replace the patient's stored evidence items with those of this scoring."""
    for old in session.scalars(select(EvidenceItem).where(EvidenceItem.patient_id == patient.id)):
        session.delete(old)
    session.flush()
    rows = rows_from_signals(patient, signals, as_of, datetime.now(UTC))
    session.add_all(rows)
    session.flush()
    return rows


def patient_evidence(session: Session, patient: Patient) -> list[EvidenceItem]:
    """The items stored when the patient was last scored; for a patient not yet scored, the
    items of its detected signals as they stand now."""
    rows = list(session.scalars(select(EvidenceItem).where(EvidenceItem.patient_id == patient.id)))
    if not rows:
        rows = rows_from_signals(patient, detect_signals(session, patient, None), None, _now())
    return _ordered(rows)


def _now() -> datetime:
    return datetime.now(UTC)


def evidence_payload(rows: list[EvidenceItem]) -> list[dict[str, object]]:
    """The evidence list of the case summary: each item with its source reference and date."""
    return [
        {
            "signalKey": r.signal_key,
            "signalName": r.signal_name,
            "sourceType": r.source_type,
            "sourceRefId": r.source_ref_id,
            "sourceTag": SOURCE_TAGS.get(r.source_type, ""),
            "date": r.source_date.isoformat() if r.source_date else None,
            "description": r.description,
            "code": r.code,
        }
        for r in rows
    ]


def attach_source_refs(session: Session, patient: Patient, node: Any) -> None:
    """Give every code match in a scoring result (`source` is "record:Type/id" or "claim:id")
    the `sourceType` and `sourceRefId` that GET /api/sources/{type}/{id} resolves."""
    records: dict[str, str] = {}
    for r in session.scalars(select(FhirResource).where(FhirResource.patient_id == patient.id)):
        records[r.id] = r.id
        records.setdefault(f"{r.resource_type}/{r.resource_fhir_id}", r.id)
        records.setdefault(r.resource_fhir_id, r.id)
    claims: dict[str, str] = {}
    for c in session.scalars(select(ClaimLine).where(ClaimLine.patient_id == patient.id)):
        claims[c.id] = c.id
        if c.claim_id:
            claims.setdefault(c.claim_id, c.id)

    def visit(value: Any) -> None:
        if isinstance(value, dict):
            source = value.get("source")
            if isinstance(source, str) and ":" in source and "sourceType" not in value:
                kind, _, rest = source.partition(":")
                ref = (records if kind == "record" else claims if kind == "claim" else {}).get(
                    rest
                ) or (records.get(rest.split("/", 1)[-1]) if kind == "record" else None)
                if ref:
                    value["sourceType"] = kind
                    value["sourceRefId"] = ref
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(node)


def _failure_reason(session: Session, row: EvidenceItem) -> str | None:
    if row.source_type not in SOURCE_TYPES or not row.source_ref_id:
        return "no source reference"
    if row.source_date is None:
        return "no date"
    if resolve_source(session, row.source_type, row.source_ref_id) is None:
        return "source not found"
    return None


def evidence_link_evaluation(session: Session) -> dict[str, object]:
    """The share of the cohort's evidence items whose source link resolves, with each failure.

    A patient that was scored uses the items stored at scoring; one that was not is read from
    its detected signals as part of the run.
    """
    total = 0
    failures: list[dict[str, object]] = []
    for patient in session.scalars(select(Patient).order_by(Patient.dataset_patient_id)):
        for row in patient_evidence(session, patient):
            total += 1
            reason = _failure_reason(session, row)
            if reason:
                failures.append(
                    {
                        "patientId": patient.dataset_patient_id,
                        "signalKey": row.signal_key,
                        "sourceType": row.source_type,
                        "sourceRefId": row.source_ref_id,
                        "reason": reason,
                    }
                )
    good = total - len(failures)
    percentage = round(100.0 * good / total, 2) if total else 100.0
    return {
        "percentage": percentage,
        "target": TARGET_PERCENT,
        "total": total,
        "resolvable": good,
        "failures": failures,
    }
