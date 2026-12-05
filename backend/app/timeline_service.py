"""Merge FHIR resources, claim lines and intake answers into one chronological timeline."""

import json
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.imaging_extraction import detect_modality, report_text, store_findings
from app.models import ClaimLine, FhirResource, IntakeAnswer, Patient
from app.schemas import (
    PortalHealthStory,
    PortalStoryGap,
    PortalStoryItem,
    SourceLink,
    TimelineGap,
    TimelineHeader,
    TimelineItem,
    TimelineResponse,
)
from app.services import SYNTHETIC_LABEL, describe_resource

GAP_MONTHS = 12

_TYPE_CATEGORY = {
    "Observation": "laboratory",
    "DiagnosticReport": "laboratory",
    "ImagingStudy": "imaging",
    "MedicationRequest": "medication",
    "MedicationStatement": "medication",
    "MedicationAdministration": "medication",
}
_KEYWORDS = (
    ("back pain", ("back pain", "back", "spine", "sacroiliac")),
    ("eye", ("eye", "uveitis", "ophthalm")),
    ("imaging", ("mri", "x-ray", "xray", "imaging", "radiograph")),
    ("medication", ("nsaid", "medication")),
)


def categorize(description: str, resource_type: str | None = None) -> str:
    """The item category: by keyword in the description, then by FHIR type, else 'other'."""
    text = description.lower()
    for category, words in _KEYWORDS:
        if any(w in text for w in words):
            return category
    return _TYPE_CATEGORY.get(resource_type or "", "other")


def _norm(value: str | None) -> str:
    return " ".join((value or "").lower().split())


def _encounter_provider(raw: dict) -> str:
    provider = raw.get("serviceProvider")
    if isinstance(provider, dict) and provider.get("display"):
        return _norm(str(provider["display"]))
    for part in raw.get("participant") or []:
        individual = part.get("individual") if isinstance(part, dict) else None
        if isinstance(individual, dict) and individual.get("display"):
            return _norm(str(individual["display"]))
    return ""


_PROCEDURE_NAMES = {
    "99213": "Office visit",
    "99244": "Specialty visit",
    "72148": "MRI of the sacroiliac joints",
    "72202": "Sacroiliac X-ray",
    "97110": "Physiotherapy visit",
    "92004": "Eye examination",
}


def _claim_description(line: ClaimLine) -> str:
    codes = [_PROCEDURE_NAMES.get(str(c), str(c)) for c in line.procedure_codes]
    codes = codes or [str(c) for c in line.diagnosis_codes]
    return "Claim: " + (", ".join(codes) if codes else "service")


SOURCE_TAGS = {
    "record": "Record",
    "claim": "Insurance claim",
    "intake": "You told us",
    "finding": "Record",
}
_REPORT_TYPES = ("DiagnosticReport", "ImagingStudy")
# The sources a patient's history can come from; "finding" is a quote inside a record.
HISTORY_SOURCES = ("record", "claim", "intake")
NOT_IN_RECORDS_OR_CLAIMS = "Not present in records or claims"
# Care a patient can report in the intake that a record or claim would also show.
_CARE_KEYWORDS = ("chiropract", "physio", "acupunct", "osteopath", "massage")


def _link(source_type: str, ref_id: str) -> SourceLink:
    return SourceLink(tag=SOURCE_TAGS[source_type], source_type=source_type, source_ref_id=ref_id)


def months_between(start: date, end: date) -> int:
    """Whole months from start to end."""
    months = (end.year - start.year) * 12 + end.month - start.month
    if end.day < start.day:
        months -= 1
    return max(months, 0)


def build_items(session: Session, patient: Patient) -> list[TimelineItem]:
    """All dated items, oldest first, with an encounter and a matching claim line combined."""
    resources = session.scalars(
        select(FhirResource).where(
            FhirResource.patient_id == patient.id, FhirResource.resource_type != "Patient"
        )
    ).all()
    claims = session.scalars(select(ClaimLine).where(ClaimLine.patient_id == patient.id)).all()
    answers = session.scalars(
        select(IntakeAnswer).where(IntakeAnswer.patient_id == patient.id)
    ).all()

    claim_pool = [c for c in claims if c.service_date is not None]
    entries: list[tuple[date, str, TimelineItem]] = []

    for r in resources:
        if r.effective_date is None:
            continue
        description = describe_resource(r.resource)
        sources = ["record"]
        links = [_link("record", r.id)]
        category = categorize(description, r.resource_type)
        if r.resource_type in _REPORT_TYPES and report_text(r.resource):
            if detect_modality(r.resource) != "unknown":
                category = "imaging"
            for f in store_findings(session, r):
                links.append(_link("finding", f.id))
        if r.resource_type == "Encounter":
            provider = _encounter_provider(r.resource)
            match = next(
                (
                    c
                    for c in claim_pool
                    if c.service_date == r.effective_date
                    and provider
                    and _norm(c.provider) == provider
                ),
                None,
            )
            if match is not None:
                claim_pool.remove(match)
                sources.append("claim")
                links.append(_link("claim", match.id))
        entries.append(
            (
                r.effective_date,
                r.id,
                TimelineItem(
                    id=r.id,
                    date=r.effective_date.isoformat(),
                    description=description,
                    category=category,
                    sources=sources,
                    source_links=links,
                ),
            )
        )

    for c in claim_pool:
        assert c.service_date is not None
        description = _claim_description(c)
        entries.append(
            (
                c.service_date,
                c.id,
                TimelineItem(
                    id=c.id,
                    date=c.service_date.isoformat(),
                    description=description,
                    category=categorize(description),
                    sources=["claim"],
                    source_links=[_link("claim", c.id)],
                ),
            )
        )

    for a in answers:
        day = a.answered_at.date()
        entries.append(
            (
                day,
                a.id,
                TimelineItem(
                    id=a.id,
                    date=day.isoformat(),
                    description=f"Intake: {a.question_id}: {a.answer}",
                    category="intake",
                    sources=["intake"],
                    source_links=[_link("intake", a.id)],
                ),
            )
        )

    covered = {
        e[2].category for e in entries if "intake" not in e[2].sources and e[2].category != "other"
    }
    # Everything a record or claim says, to find out whether it shows the care an answer names.
    backing = [
        f"{describe_resource(r.resource)} {json.dumps(r.resource, default=str)}".lower()
        for r in resources
    ]
    backing += [f"{_claim_description(c)} {c.provider or ''}".lower() for c in claims]
    for e in entries:
        item = e[2]
        if "intake" in item.sources:
            text = str(item.description.removeprefix("Intake: ")).lower()
            words = [w for w in _CARE_KEYWORDS if w in text]
            if words:
                backed = any(w in hay for hay in backing for w in words)
            else:
                backed = categorize(text) in covered
            if not backed:
                item.annotation = NOT_IN_RECORDS_OR_CLAIMS

    entries.sort(key=lambda e: (e[0], e[1]))
    return [e[2] for e in entries]


def find_gaps(items: list[TimelineItem], birth_date: date | None) -> list[TimelineGap]:
    """The unreachable-history band before the first item and gaps of 12 months or more."""
    gaps: list[TimelineGap] = []
    if not items:
        return gaps
    first = date.fromisoformat(items[0].date)
    if birth_date is not None and birth_date < first:
        gaps.append(
            TimelineGap(
                kind="unreachable_history",
                start_date=birth_date.isoformat(),
                end_date=first.isoformat(),
                months=months_between(birth_date, first),
            )
        )
    for prev, nxt in zip(items, items[1:], strict=False):
        start, end = date.fromisoformat(prev.date), date.fromisoformat(nxt.date)
        months = months_between(start, end)
        if months >= GAP_MONTHS:
            gaps.append(
                TimelineGap(
                    kind="gap",
                    start_date=start.isoformat(),
                    end_date=end.isoformat(),
                    months=months,
                )
            )
    return gaps


def _span_label(items: list[TimelineItem]) -> str:
    if not items:
        return "No history loaded"
    months = months_between(date.fromisoformat(items[0].date), date.fromisoformat(items[-1].date))
    years, rest = divmod(months, 12)
    return f"{years} years {rest} months"


GAP_MESSAGE = "We could not reach records for this period."


def build_portal_story(session: Session, patient: Patient) -> PortalHealthStory:
    """The patient's own story in plain words: no score, tier or disease name is added."""
    items = build_items(session, patient)
    story_items = []
    for i in items:
        tags = list(dict.fromkeys(SOURCE_TAGS[s] for s in i.sources))
        description = i.description
        if "intake" in i.sources:
            description = description.removeprefix("Intake: ")
        lines = [f"Source: {t}" for t in tags]
        if i.annotation:
            lines.append("Not shown in your records or claims.")
        story_items.append(
            PortalStoryItem(
                id=i.id,
                date=i.date,
                description=description,
                source_tags=tags,
                detail_lines=lines,
            )
        )
    gaps = [
        PortalStoryGap(start_date=g.start_date, end_date=g.end_date, message=GAP_MESSAGE)
        for g in find_gaps(items, patient.birth_date)
    ]
    return PortalHealthStory(label=SYNTHETIC_LABEL, items=story_items, gaps=gaps)


def build_timeline(
    session: Session, patient: Patient, categories: list[str] | None = None
) -> TimelineResponse:
    """The timeline after the category filter, with the hidden count, gaps and header."""
    items = build_items(session, patient)
    wanted = {c.lower() for c in categories or [] if c}
    shown = [i for i in items if i.category in wanted] if wanted else items
    sources = sorted({s for i in items for s in i.sources})
    return TimelineResponse(
        label=SYNTHETIC_LABEL,
        patient_id=patient.id,
        header=TimelineHeader(
            earliest_reachable_date=items[0].date if items else None,
            span=_span_label(items),
            sources_present=sources,
            sources_absent=[s for s in HISTORY_SOURCES if s not in sources],
        ),
        items=shown,
        gaps=find_gaps(items, patient.birth_date),
        hidden_count=len(items) - len(shown),
    )
