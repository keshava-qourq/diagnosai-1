"""ASAS and SPARTAN referral criteria, evaluated from the data on or before a date (AC-029 to AC-031).

A criterion whose underlying data is absent is "unknown" with the reason
"unknown — data not available"; it is never "not_met".
"""

import re
from collections.abc import Callable
from datetime import UTC, date, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.condition_pack.schema import Pack
from app.models import CriteriaResultRow, Patient
from app.schemas import (
    CriteriaResults,
    CriterionResult,
    DetectedSignal,
    SignalItem,
    SourceLink,
    SpartanItemPoints,
    SpartanResult,
)
from app.signals.base import TAGS, Evidence, Item, matching_code
from app.signals.diagnosis import BACK_PAIN, _age_on
from app.signals.intake import UNKNOWN_ANSWERS
from app.signals.labs import detect_labs

MET = "met"
NOT_MET = "not_met"
UNKNOWN = "unknown"
NO_DATA = "unknown — data not available"

_IMAGING_KINDS = ("DiagnosticReport", "ImagingStudy")
_EYE_WORDS = ("eye", "ophthalm", "uveitis")
_DEFAULT_CRP_LIMIT = 5.0
_NUMBER = re.compile(r"\d+(?:\.\d+)?")


def _months_between(start: date, end: date) -> int:
    return (end.year - start.year) * 12 + end.month - start.month - (end.day < start.day)


def _signal_item(item: Item, code: str | None = None) -> SignalItem:
    return SignalItem(
        source_type=item.source_type,
        source_ref_id=item.ref_id,
        date=item.date.isoformat() if item.date else None,
        description=item.description,
        code=code,
        provider=item.provider,
    )


def _links(items: list[Item]) -> list[SourceLink]:
    return [
        SourceLink(tag=TAGS[i.source_type], source_type=i.source_type, source_ref_id=i.ref_id)
        for i in items
    ]


def _result(
    key: str,
    name: str,
    status: str,
    reason: str | None = None,
    items: list[Item] | None = None,
    codes: dict[str, str] | None = None,
) -> CriterionResult:
    found = sorted(
        items or [], key=lambda i: (i.date is None, i.date or date.min, i.source_type, i.ref_id)
    )
    dates = sorted({i.date.isoformat() for i in found if i.date})
    return CriterionResult(
        key=key,
        name=name,
        status=status,
        reason=reason,
        dates=dates if status == MET else [],
        items=[_signal_item(i, (codes or {}).get(i.ref_id)) for i in found],
        source_links=_links(found),
    )


RESOLUTIONS = {
    "asas-entry": "Back pain history with dates and the date of birth not on file",
    "hla-b27": "HLA-B27 never ordered",
    "raised-crp": "CRP never measured",
    "sacroiliac-imaging": "Sacroiliac imaging never done",
    "uveitis": "No eye care or uveitis history on file; ask about eye inflammation",
    "morning-stiffness": "Morning stiffness duration not asked",
    "night-pain": "Night pain not asked",
    "improvement-with-exercise": "Response to exercise not asked",
    "alternating-buttock-pain": "Alternating buttock pain not asked",
    "back_pain": "Back pain history with dates and the date of birth not on file",
    "hla_b27": "HLA-B27 never ordered",
    "raised_crp": "CRP never measured",
}
_STIFFNESS_MINUTES = 30


def _resolution(key: str) -> str:
    return RESOLUTIONS.get(key, "Collect the missing data")


def _unknown(key: str, name: str) -> CriterionResult:
    return CriterionResult(
        key=key, name=name, status=UNKNOWN, reason=NO_DATA, resolution=_resolution(key)
    )


def stiffness_flag(evidence: Evidence) -> CriterionResult:
    """Morning stiffness of 30 minutes or more, from the patient's own intake answer."""
    key, name = "morning-stiffness", "Morning stiffness of 30+ minutes"
    answers = [a for a in evidence.answers if a.question_id == "morning-stiffness"]
    if not answers:
        return _unknown(key, name)
    latest = answers[-1]
    text = (latest.answer or "").lower()
    found = _NUMBER.findall(text)
    if not found:
        return _unknown(key, name)
    minutes = float(found[0]) * (60 if "hour" in text or "hr" in text else 1)
    if minutes >= _STIFFNESS_MINUTES:
        reason = f"Patient reported morning stiffness of {latest.answer}"
        return _result(key, name, MET, reason, [latest])
    reason = f"Patient reported morning stiffness of only {latest.answer}"
    return _result(key, name, NOT_MET, reason, [latest])


def _not_sure(answer: str | None) -> bool:
    text = (answer or "").strip().lower().replace("’", "'")
    return not text or any(u in text for u in UNKNOWN_ANSWERS)


def _yes_no(text: str) -> bool | None:
    word = text.strip()
    if word.startswith("yes"):
        return True
    return False if word.startswith("no") else None


def _helps_with_exercise(text: str) -> bool | None:
    if "exercise" in text or "both" in text:
        return True
    return False if "rest" in text or "neither" in text else None


def _answer_flag(
    evidence: Evidence, key: str, name: str, judge: Callable[[str], bool | None]
) -> CriterionResult:
    """A flag read from the patient's own answer to the intake question of the same key.

    No answer, "not sure" or an answer that cannot be read is unknown, never not_met.
    """
    answers = [a for a in evidence.answers if a.question_id == key]
    if not answers:
        return _unknown(key, name)
    latest = answers[-1]
    if _not_sure(latest.answer):
        reason = f"{NO_DATA}; the patient was not sure"
        return CriterionResult(
            key=key,
            name=name,
            status=UNKNOWN,
            reason=reason,
            resolution="The patient was not sure; ask again at the visit",
        )
    verdict = judge((latest.answer or "").lower())
    if verdict is None:
        return _unknown(key, name)
    reason = f"Patient reported: {latest.answer}"
    return _result(key, name, MET if verdict else NOT_MET, reason, [latest])


def intake_flags(evidence: Evidence) -> dict[str, CriterionResult]:
    """The symptom flags the patient answers in the intake."""
    return {
        "night-pain": _answer_flag(evidence, "night-pain", "Night pain", _yes_no),
        "improvement-with-exercise": _answer_flag(
            evidence,
            "improvement-with-exercise",
            "Pain improves with exercise",
            _helps_with_exercise,
        ),
        "alternating-buttock-pain": _answer_flag(
            evidence, "alternating-buttock-pain", "Alternating buttock pain", _yes_no
        ),
    }


def _all(evidence: Evidence) -> list[Item]:
    return [*evidence.records, *evidence.claims]


def _with_codes(evidence: Evidence, prefixes: tuple[str, ...]) -> tuple[list[Item], dict[str, str]]:
    codes: dict[str, str] = {}
    items = []
    for item in _all(evidence):
        code = matching_code(item, prefixes) if prefixes else None
        if code:
            codes[item.ref_id] = code
            items.append(item)
    return items, codes


def _back_pain(evidence: Evidence, pack: Pack) -> tuple[list[Item], dict[str, str]]:
    prefixes = (*BACK_PAIN, *pack.code_sets.get("inflammatory_back_pain", ()))
    return _with_codes(evidence, prefixes)


def _onset(evidence: Evidence, items: list[Item]) -> tuple[date | None, int | None]:
    dated = [i.date for i in items if i.date]
    if not dated or evidence.birth_date is None:
        return None, None
    first = min(dated)
    return first, _age_on(evidence.birth_date, first)


def asas_entry(evidence: Evidence, pack: Pack) -> CriterionResult:
    """Back pain for the configured months or more, starting before the configured age."""
    key = "asas-entry"
    name = (
        f"ASAS entry: back pain of {pack.asas_min_months}+ months "
        f"starting before age {pack.asas_max_onset_age}"
    )
    items, codes = _back_pain(evidence, pack)
    first, age = _onset(evidence, items)
    if first is None or age is None:
        return _unknown(key, name)
    dated = [i.date for i in items if i.date]
    end = evidence.as_of or max(dated)
    if age >= pack.asas_max_onset_age:
        reason = (
            f"Back pain began at age {age}, which is after {pack.asas_max_onset_age}"
            if age > pack.asas_max_onset_age
            else f"Back pain began at age {age}, not before {pack.asas_max_onset_age}"
        )
        return _result(key, name, NOT_MET, reason, items, codes)
    months = _months_between(first, end)
    if months < pack.asas_min_months:
        reason = f"Back pain has lasted less than {pack.asas_min_months} months"
        return _result(key, name, NOT_MET, reason, items, codes)
    reason = (
        f"Back pain from {first.isoformat()} ({months} months), began at age {age}, "
        f"before {pack.asas_max_onset_age}"
    )
    return _result(key, name, MET, reason, items, codes)


def _lab(signals: list[DetectedSignal], key: str) -> DetectedSignal | None:
    return next((s for s in signals if s.key == key), None)


def _lab_items(signal: DetectedSignal) -> list[Item]:
    return [
        Item(
            i.source_type,
            i.source_ref_id,
            date.fromisoformat(i.date) if i.date else None,
            i.description,
        )
        for i in signal.items
    ]


def hla_b27_flag(evidence: Evidence, pack: Pack, signals: list[DetectedSignal]) -> CriterionResult:
    key, name = "hla-b27", "HLA-B27 positive"
    items, codes = _with_codes(evidence, tuple(pack.code_sets.get("hla_b27", ())))
    lab = _lab(signals, "hla-b27")
    if lab is not None:
        text = (lab.value or "").lower()
        negative = any(w in text for w in ("neg", "not detected", "absent"))
        if negative:
            return _result(key, name, NOT_MET, "A negative HLA-B27 result exists", _lab_items(lab))
        if any(w in text for w in ("pos", "detected", "present")):
            return _result(key, name, MET, "HLA-B27 result is positive", _lab_items(lab))
        if not items:
            return _unknown(key, name)
    if items:
        return _result(key, name, MET, "HLA-B27 is recorded", items, codes)
    return _unknown(key, name)


def crp_value(signals: list[DetectedSignal]) -> tuple[DetectedSignal | None, bool | None]:
    """The latest CRP result and whether it is above the top of its reference range."""
    lab = _lab(signals, "crp")
    if lab is None or lab.value is None:
        return lab, None
    found = _NUMBER.findall(lab.value)
    if not found:
        return lab, None
    limits = _NUMBER.findall(lab.reference_range or "")
    limit = float(limits[-1]) if limits else _DEFAULT_CRP_LIMIT
    return lab, float(found[0]) > limit


def crp_flag(signals: list[DetectedSignal]) -> CriterionResult:
    key, name = "raised-crp", "Raised CRP"
    lab, raised = crp_value(signals)
    if lab is None or raised is None:
        return _unknown(key, name)
    items = _lab_items(lab)
    if raised:
        return _result(key, name, MET, f"CRP {lab.value} is above its reference range", items)
    return _result(key, name, NOT_MET, f"CRP {lab.value} is within its reference range", items)


def imaging_flag(evidence: Evidence, pack: Pack) -> CriterionResult:
    key, name = "sacroiliac-imaging", "Sacroiliitis on imaging"
    items, codes = _with_codes(evidence, tuple(pack.code_sets.get("sacroiliitis_imaging", ())))
    if items:
        return _result(key, name, MET, "Sacroiliitis found on imaging", items, codes)
    reports = [r for r in evidence.records if r.kind in _IMAGING_KINDS]
    if not reports:
        return _unknown(key, name)
    from app.imaging_extraction import report_text  # local: keeps the import graph shallow

    hits = [r for r in reports if "sacroiliitis" in (report_text(r.raw) or "").lower()]
    if hits:
        return _result(key, name, MET, "Sacroiliitis described in an imaging report", hits)
    return _result(key, name, NOT_MET, "Imaging on file does not show sacroiliitis", reports)


def uveitis_flag(evidence: Evidence, pack: Pack) -> CriterionResult:
    key, name = "uveitis", "History of uveitis"
    items, codes = _with_codes(evidence, tuple(pack.code_sets.get("uveitis", ())))
    if items:
        return _result(key, name, MET, "Uveitis is recorded", items, codes)
    visits = [
        i
        for i in _all(evidence)
        if any(w in f"{i.description} {i.provider or ''}".lower() for w in _EYE_WORDS)
    ]
    if visits:
        return _result(key, name, NOT_MET, "Eye care on file with no uveitis recorded", visits)
    return _unknown(key, name)


def spartan(evidence: Evidence, pack: Pack, flags: dict[str, CriterionResult]) -> SpartanResult:
    """Points per item for an adult aged 45 or under, the total and the threshold result."""
    threshold = pack.spartan_threshold
    names = {
        "back_pain": "Back pain onset under 45",
        "hla_b27": "HLA-B27 positive",
        "raised_crp": "Raised CRP",
        "uveitis": "History of uveitis",
    }
    back_items, _ = _back_pain(evidence, pack)
    _, age = _onset(evidence, back_items)
    statuses = {
        "back_pain": (
            UNKNOWN if age is None else MET if age < pack.asas_max_onset_age else NOT_MET
        ),
        "hla_b27": flags["hla-b27"].status,
        "raised_crp": flags["raised-crp"].status,
        "uveitis": flags["uveitis"].status,
    }
    flag_keys = {"hla_b27": "hla-b27", "raised_crp": "raised-crp", "uveitis": "uveitis"}
    ref = evidence.as_of
    patient_age = _age_on(evidence.birth_date, ref) if evidence.birth_date and ref else None
    if patient_age is None and evidence.birth_date:
        dated = [i.date for i in _all(evidence) if i.date]
        patient_age = _age_on(evidence.birth_date, max(dated)) if dated else None
    applies = patient_age is not None and patient_age <= 45
    items = []
    total = 0
    for key, label in names.items():
        configured = pack.spartan_points[key]
        status = statuses[key]
        earned = configured if applies and status == MET else 0
        total += earned
        source = flags.get(flag_keys.get(key, ""))
        if status == UNKNOWN:
            reason: str | None = NO_DATA
        elif source is not None:
            reason = source.reason
        else:
            reason = f"Back pain began at age {age}" if age is not None else None
        links = source.source_links if source is not None else []
        if source is None and status != UNKNOWN:
            links = _links(back_items)
        items.append(
            SpartanItemPoints(
                key=key,
                name=label,
                points=earned,
                configured_points=configured,
                status=status,
                reason=reason,
                resolution=_resolution(key) if status == UNKNOWN else None,
                source_links=links,
            )
        )
    if not applies:
        statement = (
            "SPARTAN points apply to adults aged 45 or under"
            if patient_age is not None
            else "SPARTAN points cannot be evaluated — data not available"
        )
        return SpartanResult(items=items, total=0, threshold=threshold, statement=statement)
    reached = total >= threshold
    word = "is reached" if reached else "is not reached"
    return SpartanResult(
        items=items,
        total=total,
        threshold=threshold,
        threshold_reached=reached,
        statement=f"Referral threshold of {threshold} {word} (total {total})",
    )


def store_criteria(
    session: Session, patient: Patient, pack: Pack, as_of: date | None, results: dict[str, object]
) -> None:
    """Replace the patient's stored criteria results with those of this scoring."""
    for old in session.scalars(
        select(CriteriaResultRow).where(CriteriaResultRow.patient_id == patient.id)
    ):
        session.delete(old)
    session.flush()
    session.add(
        CriteriaResultRow(
            id=str(uuid4()),
            patient_id=patient.id,
            as_of=as_of,
            results=results,
            pack_checksum=pack.checksum,
            scored_at=datetime.now(UTC),
        )
    )
    session.flush()


def stored_criteria(session: Session, patient: Patient, pack: Pack) -> dict[str, object] | None:
    """The results stored by the last scoring, when made with the pack now in force."""
    row = session.scalars(
        select(CriteriaResultRow).where(CriteriaResultRow.patient_id == patient.id)
    ).first()
    return row.results if row is not None and row.pack_checksum == pack.checksum else None


def stored_scoring(
    session: Session, patient: Patient, pack: Pack | None
) -> tuple[date | None, dict[str, object] | None] | None:
    """The as-of date of the patient's last scoring and, when it was made with the pack now in
    force, its criteria results. None when the patient was never scored."""
    row = session.scalars(
        select(CriteriaResultRow).where(CriteriaResultRow.patient_id == patient.id)
    ).first()
    if row is None:
        return None
    same = pack is not None and row.pack_checksum == pack.checksum
    return row.as_of, (row.results if same else None)


def evaluate_criteria(evidence: Evidence, pack: Pack) -> CriteriaResults:
    """The ASAS entry criterion, each ASAS flag and the SPARTAN points."""
    signals = detect_labs(evidence)
    entry = asas_entry(evidence, pack)
    flags = {
        "hla-b27": hla_b27_flag(evidence, pack, signals),
        "raised-crp": crp_flag(signals),
        "sacroiliac-imaging": imaging_flag(evidence, pack),
        "uveitis": uveitis_flag(evidence, pack),
    }
    spartan_result = spartan(evidence, pack, flags)
    flags["morning-stiffness"] = stiffness_flag(evidence)
    flags.update(intake_flags(evidence))
    return CriteriaResults(
        asas_entry=entry,
        asas_flags=list(flags.values()),
        spartan=spartan_result,
    )
