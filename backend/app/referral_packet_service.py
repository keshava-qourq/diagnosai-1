"""Assembles the referral packet content from the case summary, timeline and decisions."""

from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.case_summary_models import CaseSummaryCard
from app.case_summary_service import build_case_summary
from app.condition_pack.schema import Pack
from app.decision_service import patient_decisions
from app.models import Patient
from app.referral_packet_models import PacketContent, PacketLine, PacketSection
from app.schemas import TimelineItem
from app.timeline_service import build_timeline

NONE_RECORDED = "None recorded."


def _tag(links: list) -> str | None:
    return ", ".join(dict.fromkeys(link.tag for link in links)) or None


def _section(title: str, lines: list[PacketLine]) -> PacketSection:
    return PacketSection(title=title, lines=lines or [PacketLine(text=NONE_RECORDED)])


def _evidence_for(card: CaseSummaryCard) -> list[PacketLine]:
    return [
        PacketLine(text=i.name, date=i.date, source_tag=i.source_tag) for i in card.top_evidence
    ]


def _evidence_against(card: CaseSummaryCard) -> list[PacketLine]:
    lines = [PacketLine(text=card.evidence_against_statement)]
    for i in card.evidence_against_items:
        text = f"{i.name}: {i.statement}" if i.statement else i.name
        lines.append(
            PacketLine(text=text, date=i.date, source_tag=i.source_tag or _tag(i.source_links))
        )
    return lines


def _conflicting(card: CaseSummaryCard) -> list[PacketLine]:
    return [
        PacketLine(text=i.label, date=i.date, source_tag=_tag(i.source_links))
        for i in card.conflicting_label_items
    ]


def _criteria(card: CaseSummaryCard) -> list[PacketLine]:
    c = card.criteria
    if c is None:
        return []
    lines = [
        PacketLine(
            text=f"ASAS {r.name}: {r.status.replace('_', ' ')}"
            + (f" ({r.reason})" if r.reason else "")
        )
        for r in [c.asas_entry, *c.asas_flags]
    ]
    for s in c.spartan.items:
        lines.append(
            PacketLine(text=f"SPARTAN {s.name}: {s.status.replace('_', ' ')}, {s.points} points")
        )
    lines.append(PacketLine(text=f"SPARTAN total {c.spartan.total}: {c.spartan.statement}"))
    return lines


def _alternatives(card: CaseSummaryCard) -> list[PacketLine]:
    lines = []
    for a in card.alternatives:
        step = f" Suggested review: {a.suggested_next_step}" if a.suggested_next_step else ""
        lines.append(
            PacketLine(text=f"{a.name}. {a.statement}{step}", source_tag=_tag(a.source_links))
        )
    return lines


def _workup(card: CaseSummaryCard) -> list[PacketLine]:
    lines = []
    for w in card.workup_items:
        done = f" Done {w.done_date}: {w.done_result}." if w.status == "done" else ""
        lines.append(PacketLine(text=f"{w.name} ({w.status}): {w.reason}{done}", date=w.done_date))
    return lines


def _imaging(card: CaseSummaryCard) -> list[PacketLine]:
    return [
        PacketLine(text=f"{f.modality}: {f.sentence}", date=f.date, source_tag=_tag(f.source_links))
        for f in card.imaging_findings
    ]


def _timeline_line(item: TimelineItem) -> PacketLine:
    return PacketLine(text=item.description, date=item.date, source_tag=_tag(item.source_links))


def _decisions(session: Session, patient: Patient) -> list[PacketLine]:
    return [
        PacketLine(
            text=f"{d.decision}"
            + (f", reason: {d.reason}" if d.reason else "")
            + f", by {d.author_email}, tier shown {d.tier_shown}, pack {d.pack_version}",
            date=d.recorded_at[:10],
        )
        for d in patient_decisions(session, patient)
    ]


def build_packet(
    session: Session, patient: Patient, pack: Pack, now: datetime | None = None
) -> PacketContent:
    """The packet content: every section, each item with its date and source tag."""
    card = build_case_summary(session, patient, pack, None)
    timeline = build_timeline(session, patient).items
    labs = [_timeline_line(i) for i in timeline if "lab" in i.category.lower()]
    other = [_timeline_line(i) for i in timeline if "lab" not in i.category.lower()]
    sections = [
        _section("Evidence for", _evidence_for(card)),
        _section("Evidence against", _evidence_against(card)),
        _section("Conflicting labels", _conflicting(card)),
        _section("ASAS and SPARTAN criteria, met and missing", _criteria(card)),
        _section("Named alternatives to consider", _alternatives(card)),
        _section("Suggested workup, with reasoning", _workup(card)),
        _section("Relevant timeline", other),
        _section("Labs", labs),
        _section("Imaging findings", _imaging(card)),
        _section("Recorded decision", _decisions(session, patient)),
    ]
    generated = (now or datetime.now(UTC)).date().isoformat()
    return PacketContent(
        label=card.label,
        patient_id=patient.dataset_patient_id,
        tier=card.tier,
        statement=card.statement,
        pack_name=pack.name,
        pack_version=pack.version,
        generated_at=generated,
        sections=sections,
    )
