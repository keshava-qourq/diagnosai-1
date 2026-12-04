"""Deterministic phrase matching of radiology report text into imaging findings."""

import re
import uuid
from dataclasses import dataclass
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import FhirResource, ImagingFinding, Patient

PHRASES = (
    "bone marrow edema",
    "no erosions",
    "iliac side only",
    "sacroiliitis",
    "subchondral sclerosis",
    "joint space narrowing",
)
_SENTENCE = re.compile(r"[^.!?]+[.!?]?")
_MODALITIES = (
    ("mri", ("mri", "magnetic resonance")),
    ("x-ray", ("x-ray", "xray", "radiograph")),
    ("ct", ("computed tomography", " ct ")),
    ("ultrasound", ("ultrasound", "sonograph")),
)
_NAMESPACE = uuid.UUID("6f1c2a52-6b0e-4a43-9a53-4d5f0c9c1a10")


@dataclass(frozen=True)
class Finding:
    phrase: str
    sentence: str
    start: int
    end: int
    report_date: date | None
    modality: str


def report_text(raw: dict) -> str | None:
    text = raw.get("text")
    if isinstance(text, dict):
        text = text.get("div")
    if not text:
        text = raw.get("conclusion") or raw.get("description")
    return str(text) if text else None


def detect_modality(raw: dict) -> str:
    """The imaging modality named in the resource, or 'unknown'."""
    hay = f" {raw.get('modality', '')} {raw.get('category', '')} {raw.get('code', '')} ".lower()
    hay += f" {raw.get('text', '')} "[:300].lower()
    for name, words in _MODALITIES:
        if any(w in hay for w in words):
            return name
    return "unknown"


def extract_findings(text: str, report_date: date | None, modality: str) -> list[Finding]:
    """One finding per configured phrase per sentence, quoting the sentence verbatim."""
    found: list[Finding] = []
    for m in _SENTENCE.finditer(text):
        raw = m.group()
        if not raw.strip():
            continue
        start = m.start() + len(raw) - len(raw.lstrip())
        end = m.start() + len(raw.rstrip())
        sentence = text[start:end]
        low = sentence.lower()
        for phrase in PHRASES:
            if phrase in low:
                found.append(Finding(phrase, sentence, start, end, report_date, modality))
    return found


def patient_findings(session: Session, patient: Patient) -> list[ImagingFinding]:
    """The findings of all the patient's report texts, extracted afresh and stored."""
    reports = session.scalars(
        select(FhirResource).where(
            FhirResource.patient_id == patient.id,
            FhirResource.resource_type.in_(("DiagnosticReport", "ImagingStudy")),
        )
    ).all()
    rows: list[ImagingFinding] = []
    for report in reports:
        rows.extend(store_findings(session, report))
    return sorted(
        rows,
        key=lambda f: (f.report_date is None, f.report_date, f.report_id, f.start_offset),
    )


def store_findings(session: Session, report: FhirResource) -> list[ImagingFinding]:
    """Replace the stored findings of one report with a fresh extraction (idempotent)."""
    for old in session.scalars(
        select(ImagingFinding).where(ImagingFinding.report_id == report.id)
    ).all():
        session.delete(old)
    session.flush()
    text = report_text(report.resource)
    rows: list[ImagingFinding] = []
    if text:
        modality = detect_modality(report.resource)
        for f in extract_findings(text, report.effective_date, modality):
            rows.append(
                ImagingFinding(
                    id=str(uuid.uuid5(_NAMESPACE, f"{report.id}|{f.phrase}|{f.start}")),
                    patient_id=report.patient_id,
                    report_id=report.id,
                    phrase=f.phrase,
                    sentence=f.sentence,
                    start_offset=f.start,
                    end_offset=f.end,
                    report_date=f.report_date,
                    modality=f.modality,
                )
            )
    session.add_all(rows)
    session.flush()
    return rows
