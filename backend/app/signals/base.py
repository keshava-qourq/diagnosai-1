"""The evidence the detectors read, the signal builder, and the loader as of a date."""

from dataclasses import dataclass, field
from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ClaimLine, FhirResource, IntakeAnswer, Patient
from app.schemas import DetectedSignal, SignalItem, SourceLink
from app.services import _coding_codes, describe_resource

TAGS = {"record": "Record", "claim": "Insurance claim", "intake": "You told us"}


@dataclass
class Item:
    """One record, claim line or intake answer, reduced to what the detectors need."""

    source_type: str
    ref_id: str
    date: date | None
    description: str
    codes: tuple[str, ...] = ()
    provider: str | None = None
    kind: str = ""
    raw: dict[str, Any] = field(default_factory=dict)
    question_id: str | None = None
    answer: str | None = None


@dataclass
class Evidence:
    """Everything known about one patient on or before `as_of` (None: no limit)."""

    birth_date: date | None = None
    as_of: date | None = None
    records: list[Item] = field(default_factory=list)
    claims: list[Item] = field(default_factory=list)
    answers: list[Item] = field(default_factory=list)


def normalize_code(code: str) -> str:
    """Upper-case, without dots: H20.0x and h200 compare by prefix."""
    return code.replace(".", "").replace(" ", "").upper()


def matching_code(item: Item, prefixes: tuple[str, ...]) -> str | None:
    for code in item.codes:
        if normalize_code(code).startswith(tuple(normalize_code(p) for p in prefixes)):
            return code
    return None


def make_signal(
    key: str,
    name: str,
    category: str,
    items: list[Item],
    *,
    code_by_ref: dict[str, str] | None = None,
    date_value: date | None = None,
    **extra: Any,
) -> DetectedSignal:
    """A signal built from its contributing items; date is the earliest item date."""
    ordered = sorted(items, key=lambda i: (i.date is None, i.date, i.source_type, i.ref_id))
    dates = [i.date for i in ordered if i.date]
    earliest = date_value or (min(dates) if dates else None)
    codes = code_by_ref or {}
    return DetectedSignal(
        key=key,
        name=name,
        category=category,
        tag=TAGS[ordered[0].source_type],
        date=earliest.isoformat() if earliest else None,
        items=[
            SignalItem(
                source_type=i.source_type,
                source_ref_id=i.ref_id,
                date=i.date.isoformat() if i.date else None,
                description=i.description,
                code=codes.get(i.ref_id),
                provider=i.provider,
            )
            for i in ordered
        ],
        source_links=[
            SourceLink(tag=TAGS[i.source_type], source_type=i.source_type, source_ref_id=i.ref_id)
            for i in ordered
        ],
        **extra,
    )


def _provider_of(raw: dict[str, Any]) -> str | None:
    for name in ("performer", "participant", "requester", "serviceProvider", "recorder"):
        node = raw.get(name)
        if isinstance(node, list) and node:
            node = node[0]
        if isinstance(node, dict):
            node = node.get("display") or (node.get("individual") or {}).get("display")
            if node:
                return str(node)
    return None


def load_evidence(session: Session, patient: Patient, as_of: date | None) -> Evidence:
    """Load the patient's evidence, keeping only what is dated on or before `as_of`."""

    def keep(day: date | None) -> bool:
        return as_of is None or (day is not None and day <= as_of)

    evidence = Evidence(birth_date=patient.birth_date, as_of=as_of)
    rows = session.scalars(select(FhirResource).where(FhirResource.patient_id == patient.id))
    for r in sorted(rows, key=lambda r: r.id):
        if r.resource_type == "Patient" or not keep(r.effective_date):
            continue
        evidence.records.append(
            Item(
                "record",
                r.id,
                r.effective_date,
                describe_resource(r.resource),
                tuple(_coding_codes(r.resource)),
                _provider_of(r.resource),
                r.resource_type,
                dict(r.resource),
            )
        )
    lines = session.scalars(select(ClaimLine).where(ClaimLine.patient_id == patient.id))
    for c in sorted(lines, key=lambda c: c.id):
        if not keep(c.service_date):
            continue
        codes = tuple(str(x) for x in [*(c.diagnosis_codes or []), *(c.procedure_codes or [])])
        evidence.claims.append(
            Item(
                "claim",
                c.id,
                c.service_date,
                f"Claim {c.claim_id or c.id}",
                codes,
                c.provider,
                "Claim",
                {"placeOfService": c.place_of_service},
            )
        )
    answers = session.scalars(select(IntakeAnswer).where(IntakeAnswer.patient_id == patient.id))
    for a in sorted(answers, key=lambda a: (a.answered_at, a.id)):
        day = a.answered_at.date()
        if keep(day):
            evidence.answers.append(
                Item(
                    "intake",
                    a.id,
                    day,
                    f"{a.question_id}: {a.answer}",
                    kind="IntakeAnswer",
                    question_id=a.question_id,
                    answer=a.answer,
                )
            )
    return evidence
