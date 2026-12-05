"""Resolve a source reference to its FHIR resource, claim line or intake answer."""

import re
from collections.abc import Iterable

from sqlalchemy.orm import Session

from app.imaging_extraction import report_text
from app.models import ClaimLine, FhirResource, ImagingFinding, IntakeAnswer
from app.schemas import (
    DetectedSignal,
    EvidenceLinkCompleteness,
    FailedEvidenceLink,
    QuoteOffset,
    SourceDetail,
)
from app.services import INTAKE_QUESTIONS, describe_resource
from app.timeline_service import SOURCE_TAGS

SOURCE_TYPES = tuple(SOURCE_TAGS)
_REPORT_TYPES = ("DiagnosticReport", "ImagingStudy")
_SENTENCE = re.compile(r"[^.!?]+[.!?]?")


def _offsets(text: str) -> list[QuoteOffset]:
    out = []
    for m in _SENTENCE.finditer(text):
        if m.group().strip():
            start = m.start() + len(m.group()) - len(m.group().lstrip())
            out.append(QuoteOffset(start=start, end=m.end()))
    return out


def evidence_link_completeness(
    session: Session, signals: Iterable[DetectedSignal]
) -> EvidenceLinkCompleteness:
    """Percentage of evidence items whose source link resolves, listing each failure."""
    total = 0
    failures: list[FailedEvidenceLink] = []
    for signal in signals:
        if not signal.items:
            total += 1
            failures.append(FailedEvidenceLink(signal_key=signal.key, reason="no evidence item"))
        for item in signal.items:
            total += 1
            reason = None
            if item.source_type not in SOURCE_TYPES or not item.source_ref_id:
                reason = "no source reference"
            elif item.date is None:
                reason = "no date"
            elif resolve_source(session, item.source_type, item.source_ref_id) is None:
                reason = "source not found"
            if reason:
                failures.append(
                    FailedEvidenceLink(
                        signal_key=signal.key,
                        source_type=item.source_type,
                        source_ref_id=item.source_ref_id,
                        reason=reason,
                    )
                )
    bad = len(failures)
    good = total - min(bad, total)
    pct = round(100.0 * good / total, 2) if total else 100.0
    return EvidenceLinkCompleteness(
        total=total,
        resolvable=good,
        percentage=pct,
        meets_target=not failures,
        failures=failures,
    )


def resolve_source(session: Session, source_type: str, ref_id: str) -> SourceDetail | None:
    """The detail of one source, or None when it does not exist. Type must be valid."""
    tag = SOURCE_TAGS[source_type]
    if source_type == "record":
        r = session.get(FhirResource, ref_id)
        if r is None:
            return None
        text = report_text(r.resource)
        if text is None and r.resource_type in _REPORT_TYPES:
            # A report with no narrative opens as the line that describes it.
            text = describe_resource(r.resource)
        return SourceDetail(
            source_type=source_type,
            source_ref_id=r.id,
            date=r.effective_date.isoformat() if r.effective_date else None,
            source_tag=tag,
            raw_values=dict(r.resource),
            text=text,
            quote_offsets=_offsets(text) if text else [],
        )
    if source_type == "finding":
        f = session.get(ImagingFinding, ref_id)
        report = session.get(FhirResource, f.report_id) if f else None
        if f is None or report is None:
            return None
        return SourceDetail(
            source_type=source_type,
            source_ref_id=f.id,
            date=f.report_date.isoformat() if f.report_date else None,
            source_tag=tag,
            raw_values={
                "phrase": f.phrase,
                "sentence": f.sentence,
                "modality": f.modality,
                "reportId": report.id,
                "reportDate": f.report_date.isoformat() if f.report_date else None,
            },
            text=report_text(report.resource),
            quote_offsets=[QuoteOffset(start=f.start_offset, end=f.end_offset)],
        )
    if source_type == "claim":
        c = session.get(ClaimLine, ref_id)
        if c is None:
            return None
        return SourceDetail(
            source_type=source_type,
            source_ref_id=c.id,
            date=c.service_date.isoformat() if c.service_date else None,
            source_tag=tag,
            raw_values={
                "claimId": c.claim_id,
                "serviceDate": c.service_date.isoformat() if c.service_date else None,
                "diagnosisCodes": list(c.diagnosis_codes),
                "procedureCodes": list(c.procedure_codes),
                "placeOfService": c.place_of_service,
                "provider": c.provider,
            },
        )
    a = session.get(IntakeAnswer, ref_id)
    if a is None:
        return None
    question = next(
        (q["text"] for q in INTAKE_QUESTIONS if q["questionId"] == a.question_id),
        a.question_id,
    )
    return SourceDetail(
        source_type=source_type,
        source_ref_id=a.id,
        date=a.answered_at.date().isoformat(),
        source_tag=tag,
        raw_values={
            "questionId": a.question_id,
            "answer": a.answer,
            "answeredAt": a.answered_at.isoformat(),
        },
        question=question,
        answer=a.answer,
    )
