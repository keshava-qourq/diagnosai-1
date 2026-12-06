"""Builds the one-page case summary from a scoring result.

The wording is a consideration with its reasons, never a diagnosis, and the summary holds no
treatment, prescription, test order, appointment or billing action.
"""

import re
from datetime import date
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.case_summary_models import (
    DOMAIN_ASSUMPTION,
    CardEvidenceItem,
    CaseSummaryCard,
    ConfiguredAlternative,
    EvidenceAgainstSection,
    ImagingFindingItem,
)
from app.condition_pack.schema import Pack
from app.criteria_service import crp_value, stored_scoring
from app.evidence_service import attach_source_refs
from app.imaging_extraction import patient_findings
from app.models import ClaimLine, FhirResource, IntakeAnswer, Patient
from app.outcome_service import author_email, outcome_history, to_read
from app.replay_service import history_dates
from app.schemas import (
    ConflictingLabelItem,
    CounterEvidenceRule,
    CriteriaResults,
    DetectedSignal,
    EvidenceAgainstItem,
    LookAlike,
    NamedAlternative,
    SourceLink,
    WorkupItem,
)
from app.services import INSUFFICIENT_TIER, SYNTHETIC_LABEL, describe_resource, score_patient
from app.signals.base import TAGS
from app.signals.medication import NSAID_NAMES

MAX_TOP_EVIDENCE = 5
NO_EVIDENCE_AGAINST = "No counter-evidence was found in the records reviewed."

# The pack rule that each detected signal restates, so one finding is listed once.
PACK_TO_DETECTED = {
    "back_pain": "chronic-back-pain-onset-under-45",
    "hla_b27": "hla-b27",
    "uveitis": "uveitis",
    "psoriasis": "psoriasis",
    "ibd": "ibd",
    "nsaid": "nsaid-response",
}
_POSITIVE_WORDS = ("positive", "elevated", "raised", "high")
# An answer that settles an ASAS flag outranks other equally weighted items.
_CRITERION_ANSWERS = ("intake-morning-stiffness",)

# The pack's workup lines are worded as instructions; the summary shows them as considerations.
_WORKUP_REWRITES = (
    (re.compile(r"^\s*order\s+", re.I), "Laboratory testing to consider: "),
    (re.compile(r"^\s*request\s+", re.I), "Imaging to consider: "),
    (re.compile(r"^\s*refer to\s+", re.I), "Specialist input to consider: "),
)


def tier_label(tier: str) -> str:
    """The tier as the clinician reads it: High, Moderate, Low or Insufficient history."""
    word = "moderate" if tier.lower() == "medium" else tier
    return word[:1].upper() + word[1:]


def workup_as_consideration(line: str) -> str:
    """Rewords one workup line from an instruction to a consideration."""
    for pattern, prefix in _WORKUP_REWRITES:
        if pattern.match(line):
            return prefix + pattern.sub("", line, count=1).rstrip(". ") + "."
    return f"For consideration: {line.rstrip('. ')}."


def _tag(source_type: object) -> str:
    return TAGS.get(str(source_type), "Record")


def _joined(codes: list[str]) -> str | None:
    """The distinct codes in the order found, as one text, or None when there are none."""
    seen = list(dict.fromkeys(c for c in codes if c))
    return ", ".join(seen) if seen else None


def _from_signal(sig: DetectedSignal) -> CardEvidenceItem:
    return CardEvidenceItem(
        key=sig.key,
        name=sig.name,
        date=sig.date,
        source_tag=sig.tag,
        source_links=sig.source_links,
        code=_joined([str(i.code) for i in sig.items if i.code]),
    )


def _from_rule(rule: dict[str, Any], with_code: bool = True) -> CardEvidenceItem:
    evidence = [e for e in rule.get("evidence") or [] if isinstance(e, dict)]
    evidence.sort(key=lambda e: (e.get("date") is None, e.get("date") or ""))
    first = evidence[0] if evidence else {}
    links = [
        SourceLink(
            tag=_tag(e["sourceType"]),
            source_type=str(e["sourceType"]),
            source_ref_id=str(e["sourceRefId"]),
        )
        for e in evidence
        if e.get("sourceType") and e.get("sourceRefId")
    ]
    source_type = first.get("sourceType") or str(first.get("source") or "").partition(":")[0]
    code = _joined([str(e["code"]) for e in evidence if e.get("code")]) if with_code else None
    return CardEvidenceItem(
        key=str(rule["id"]),
        name=str(rule["label"]),
        date=first.get("date"),
        source_tag=_tag(source_type),
        source_links=links,
        code=code,
    )


def _is_positive_lab(sig: DetectedSignal) -> bool:
    if sig.category != "laboratory":
        return True
    if sig.key == "crp":
        return crp_value([sig])[1] is True
    value = (sig.value or "").lower()
    return any(w in value for w in _POSITIVE_WORDS)


def top_evidence(result: dict[str, Any], pack: Pack | None = None) -> list[CardEvidenceItem]:
    """Up to five items: the heaviest pack rules first, then other detected signals.

    With the pack, a rule that matches a phrase in the records (not a code set) shows no code.
    """
    coded = {r.id for r in pack.signals if r.code_set} if pack is not None else None
    detected: dict[str, DetectedSignal] = {s.key: s for s in result.get("detectedSignals") or []}
    used: set[str] = set()
    ranked: list[tuple[int, CardEvidenceItem]] = []
    for rule in result.get("signals") or []:
        key = PACK_TO_DETECTED.get(rule["id"])
        sig = detected.get(key) if key else None
        if sig is not None:
            used.add(sig.key)
            ranked.append((int(rule["weight"]), _from_signal(sig)))
        else:
            with_code = coded is None or rule["id"] in coded
            ranked.append((int(rule["weight"]), _from_rule(rule, with_code)))
    for key, sig in detected.items():
        if key not in used and _is_positive_lab(sig):
            ranked.append((0, _from_signal(sig)))
    # Items backed by insurance claim lines come first, then the rest; heaviest first in each.
    ranked.sort(
        key=lambda r: (
            r[1].source_tag != _tag("claim"),
            -r[0],
            r[1].key not in _CRITERION_ANSWERS,
            r[1].date is None,
            r[1].date or "",
            r[1].name,
        )
    )
    return [item for _, item in ranked[:MAX_TOP_EVIDENCE]]


def _rules_tier(pack: Pack, score: float) -> str:
    if score >= pack.high_threshold:
        return "high"
    return "moderate" if score >= pack.medium_threshold else "low"


def conflicting_labels(pack: Pack, result: dict[str, Any]) -> list[str]:
    """A note when the imported model score and the rules score point to different tiers."""
    model = result.get("modelScore")
    if not model or result["tier"] == INSUFFICIENT_TIER:
        return []
    by_rules = _rules_tier(pack, float(result["rulesScore"]))
    by_model = _rules_tier(pack, float(model["score"]) * 100)
    if by_rules == by_model:
        return []
    return [
        f"The rules score points to {by_rules} while the imported model score "
        f"({model['modelName']} {model['modelVersion']}) points to {by_model}."
    ]


# Plain wording of the pack's counter-evidence rules, for the clinician reading the summary.
_RULE_WORDING = {
    "postpartum_onset": "Onset five months after delivery",
    "iliac_side_only_sclerosis": "Sclerosis on the iliac side of the joint only",
    "no_erosions": "No erosions on imaging",
    "normal_crp": "Normal CRP",
    "pain_worse_standing": "Pain worse with standing",
}
# Words that make a condition an existing label that conflicts with an axSpA flag.
CONFLICTING_LABEL_WORDS = ("fibromyalgia", "anxiety")
_NORMAL_CRP_MAX = 5.0
_NSAID_WORDS = ("nsaid", "naproxen", "ibuprofen", "diclofenac", "celecoxib", "indometacin")
RULE_OUT_STATEMENT = "A negative HLA-B27 and a normal CRP do not rule out axSpA."
FIBROMYALGIA_FIT_STATEMENT = (
    "The heel pain and the NSAID response in the record fit fibromyalgia poorly."
)


def against_statement(count: int) -> str:
    """The sentence above the evidence-against list; explicit when nothing was found."""
    return f"{count} item(s) weigh against the consideration." if count else NO_EVIDENCE_AGAINST


def _against_from_rule(rule: CounterEvidenceRule) -> EvidenceAgainstItem:
    card = _from_rule(rule.model_dump(by_alias=True) | {"label": rule.name}, with_code=False)
    first = card.source_links[0] if card.source_links else None
    return EvidenceAgainstItem(
        key=card.key,
        name=_RULE_WORDING.get(card.key, card.name),
        statement=rule.statement,
        date=card.date,
        source_tag=card.source_tag,
        source_type=first.source_type if first else None,
        source_ref_id=first.source_ref_id if first else None,
        source_links=card.source_links,
    )


def _records(session: Session, patient: Patient, as_of: str | None) -> list[FhirResource]:
    rows = session.scalars(
        select(FhirResource).where(
            FhirResource.patient_id == patient.id, FhirResource.resource_type != "Patient"
        )
    ).all()
    kept = [
        r
        for r in rows
        if as_of is None or (r.effective_date and r.effective_date.isoformat() <= as_of)
    ]
    return sorted(kept, key=lambda r: (r.effective_date is None, r.effective_date, r.id))


def _link(r: FhirResource) -> SourceLink:
    return SourceLink(tag=_tag("record"), source_type="record", source_ref_id=r.id)


def _lab_value(raw: dict[str, Any]) -> tuple[str, float | None]:
    qty = raw.get("valueQuantity")
    number = None
    if isinstance(qty, dict) and isinstance(qty.get("value"), int | float):
        number = float(qty["value"])
    return str(raw.get("valueString") or "").lower(), number


def _lab_item(r: FhirResource, key: str, name: str, statement: str) -> EvidenceAgainstItem:
    link = _link(r)
    return EvidenceAgainstItem(
        key=key,
        name=name,
        statement=statement,
        date=r.effective_date.isoformat() if r.effective_date else None,
        source_tag=link.tag,
        source_type=link.source_type,
        source_ref_id=link.source_ref_id,
        source_links=[link],
    )


def lab_evidence_against(records: list[FhirResource]) -> list[EvidenceAgainstItem]:
    """The latest negative HLA-B27 and the latest normal CRP in the records, when present."""
    found: dict[str, EvidenceAgainstItem] = {}
    for r in records:
        if r.resource_type != "Observation":
            continue
        text = describe_resource(r.resource).lower()
        word, number = _lab_value(r.resource)
        if "hla-b27" in text or "hla b27" in text:
            found.pop("hla_b27_negative", None)
            if "negative" in word or "negative" in text:
                found["hla_b27_negative"] = _lab_item(
                    r, "hla_b27_negative", "HLA-B27 negative", RULE_OUT_STATEMENT
                )
        elif "crp" in text or "c-reactive" in text:
            found.pop("normal_crp", None)
            if number is not None and number <= _NORMAL_CRP_MAX:
                found["normal_crp"] = _lab_item(r, "normal_crp", "Normal CRP", RULE_OUT_STATEMENT)
    return list(found.values())


def conflicting_label_items(records: list[FhirResource]) -> list[ConflictingLabelItem]:
    """The conditions in the record whose label conflicts with the flag, with dates."""
    items = []
    for r in records:
        label = describe_resource(r.resource)
        if r.resource_type == "Condition" and any(
            w in label.lower() for w in CONFLICTING_LABEL_WORDS
        ):
            link = _link(r)
            items.append(
                ConflictingLabelItem(
                    label=label,
                    date=r.effective_date.isoformat() if r.effective_date else None,
                    source_type=link.source_type,
                    source_ref_id=link.source_ref_id,
                    source_links=[link],
                )
            )
    return items


def plain_statements(
    labels: list[ConflictingLabelItem],
    against: list[EvidenceAgainstItem],
    records: list[FhirResource],
) -> list[str]:
    """Plain statements that keep a negative lab or a conflicting label from over-weighing."""
    statements: list[str] = []
    if any(i.key in ("hla_b27_negative", "normal_crp") for i in against):
        statements.append(RULE_OUT_STATEMENT)
    texts = [describe_resource(r.resource).lower() for r in records]
    fibro = any("fibromyalgia" in item.label.lower() for item in labels)
    heel = any("heel pain" in t for t in texts)
    nsaid = any(w in t for t in texts for w in _NSAID_WORDS)
    if fibro and heel and nsaid:
        statements.append(FIBROMYALGIA_FIT_STATEMENT)
    return statements


_NEXT_STEPS = {
    "osteitis_condensans_ilii": (
        "Rheumatology review of the imaging to consider; no treatment change."
    ),
    "fibromyalgia_pattern": (
        "Clinical review of the widespread pain pattern to consider; no treatment change."
    ),
}
_DEFAULT_NEXT_STEP = "Clinician review of this pattern to consider; no treatment change."
_REVIEW_NAMES = {
    "osteitis_condensans_ilii": "Rheumatology review of the imaging",
    "fibromyalgia_pattern": "Clinical review of the widespread pain pattern",
}
_DEFAULT_REVIEW_NAME = "Clinician review of this pattern"


def named_alternatives_from(
    looks: list[LookAlike], pack_name: str | None = None
) -> list[ConfiguredAlternative]:
    """The pack's configured look-alikes that name an alternative, as patterns to consider."""
    out = []
    for look in looks:
        if not look.alternative or look.alternative == look.name:
            continue
        out.append(
            ConfiguredAlternative(
                pack_name=pack_name,
                id=look.id,
                name=look.alternative,
                supporting_items=look.evidence,
                source_links=look.source_links,
                suggested_next_step=_NEXT_STEPS.get(look.id, _DEFAULT_NEXT_STEP),
                statement=(
                    f"{look.alternative[:1].upper()}{look.alternative[1:]} is a pattern to "
                    "consider that may fit better than axial spondyloarthritis. "
                    "It is not a diagnosis."
                ),
            )
        )
    return out


def _review_item(alt: NamedAlternative) -> WorkupItem:
    """The review an alternative suggests, with a reason that points at its supporting items."""
    support = next((s.description for s in alt.supporting_items if s.description), None)
    given = f", given {support}" if support else ""
    return WorkupItem(
        name=_REVIEW_NAMES.get(alt.id, _DEFAULT_REVIEW_NAME),
        status="suggested",
        reason=f"Would check whether the {alt.name} fits better{given}.",
        source_links=alt.source_links,
    )


_LABS = (
    ("HLA-B27", ("hla-b27", "hla b27"), "the HLA-B27 item of the ASAS entry criterion"),
    ("CRP", ("crp", "c-reactive"), "the raised-CRP inflammatory-marker item of the criteria"),
    ("ESR", ("esr", "sedimentation"), "the inflammatory-marker item of the criteria"),
)
_MRI_NAME = "MRI of the sacroiliac joints"
_REFERRAL_NAME = "Rheumatology referral"


def _result_text(r: FhirResource) -> str:
    raw = r.resource
    if raw.get("valueString"):
        return str(raw["valueString"])
    qty = raw.get("valueQuantity")
    if isinstance(qty, dict) and qty.get("value") is not None:
        return f"{qty['value']} {qty.get('unit') or ''}".strip()
    return describe_resource(raw)


def _latest(
    records: list[FhirResource], words: tuple[str, ...], kinds: tuple[str, ...]
) -> FhirResource | None:
    found = None
    for r in records:
        text = describe_resource(r.resource).lower()
        if r.resource_type in kinds and any(w in text for w in words):
            found = r
    return found


def _is_mri(r: FhirResource) -> bool:
    text = describe_resource(r.resource).lower()
    return ("mri" in text or "magnetic resonance" in text) and (
        "sacroiliac" in text or "si joint" in text
    )


def _evidence_phrase(top: list[CardEvidenceItem]) -> str:
    names = [i.name for i in top[:2]]
    return " and ".join(names)


def workup_items(
    tier: str,
    records: list[FhirResource],
    top: list[CardEvidenceItem],
    alternatives: list[NamedAlternative] | None = None,
) -> list[WorkupItem]:
    """The workup as suggestions with a one-line reason; tests on record come back as done.

    Moderate considers laboratory tests; High adds imaging and a specialist referral. Each
    named alternative adds the review it suggests.
    """
    if tier == INSUFFICIENT_TIER:
        return []
    own = _evidence_phrase(top)
    own_text = f" given this patient's {own}" if own else ""
    items: list[WorkupItem] = []
    high = tier.lower() == "high"
    for name, words, criterion in _LABS:
        if name == "HLA-B27" and not high:
            continue
        r = _latest(records, words, ("Observation",))
        items.append(_item(name, r, f"Would resolve {criterion}{own_text}."))
    if high:
        mri = next((r for r in reversed(records) if _is_mri(r)), None)
        items.append(
            _item(
                _MRI_NAME,
                mri,
                "Would show whether sacroiliitis is present, the imaging arm of the "
                f"criteria{own_text}.",
            )
        )
        items.append(
            WorkupItem(
                name=_REFERRAL_NAME,
                status="suggested",
                reason=f"Specialist input to consider on the pattern of evidence{own_text}.",
            )
        )
    items += [_review_item(alt) for alt in alternatives or []]
    return items


def _item(name: str, record: FhirResource | None, reason: str) -> WorkupItem:
    if record is None:
        return WorkupItem(name=name, status="suggested", reason=reason)
    link = _link(record)
    day = record.effective_date.isoformat() if record.effective_date else None
    return WorkupItem(
        name=name,
        status="done",
        reason=f"Already done on {day or 'an undated record'}; not suggested again.",
        done_date=day,
        done_result=_result_text(record),
        source_links=[link],
    )


def _statement(tier: str) -> str:
    if tier == INSUFFICIENT_TIER:
        return (
            "There is not enough history to form a consideration; the missing inputs are "
            "listed under what we need. This is not a diagnosis."
        )
    return (
        f"A consideration of possible axial spondyloarthritis at the {tier_label(tier)} tier, "
        "with the reasons below. It is a consideration for the clinician, not a diagnosis."
    )


def _number(value: object) -> int | None:
    return int(value) if isinstance(value, int | float) and not isinstance(value, bool) else None


def assemble(
    pack: Pack,
    patient: Patient,
    result: dict[str, Any],
    criteria: dict[str, Any] | None = None,
    records: list[FhirResource] | None = None,
) -> CaseSummaryCard:
    """The summary page from one scoring result; `criteria` overrides the result's criteria."""
    tier = str(result["tier"])
    top = top_evidence(result, pack)
    needs = [str(n) for n in result.get("whatWeNeed") or []]
    insufficient = tier == INSUFFICIENT_TIER
    workup: list[str] = []
    reasoning: str | None = None
    if not insufficient:
        workup = [workup_as_consideration(w) for w in result.get("workup") or []]
        because = ", ".join(i.name for i in top) or "the records reviewed"
        reasoning = (
            f"Considered because the {tier_label(tier)} tier rests on: {because}. "
            "These are points to weigh, not instructions."
        )
    against = [CounterEvidenceRule.model_validate(c) for c in result.get("counterEvidence") or []]
    raw_criteria = criteria or result.get("criteriaResults")
    looks = [LookAlike.model_validate(item) for item in result.get("lookAlikes") or []]
    rows = records or []
    items_against = [_against_from_rule(r) for r in against]
    present = {i.key for i in items_against}
    items_against += [i for i in lab_evidence_against(rows) if i.key not in present]
    label_items = conflicting_label_items(rows)
    alternatives = named_alternatives_from(looks, pack.name)
    workup_list = workup_items(tier, rows, top, alternatives)
    parsed = CriteriaResults.model_validate(raw_criteria) if raw_criteria else None
    asas = (
        {
            "entry": parsed.asas_entry.model_dump(by_alias=True),
            "flags": [f.model_dump(by_alias=True) for f in parsed.asas_flags],
        }
        if parsed is not None
        else None
    )
    statement_against = against_statement(len(items_against))
    return CaseSummaryCard(
        label=SYNTHETIC_LABEL,
        domain_assumption=DOMAIN_ASSUMPTION,
        patient_id=patient.dataset_patient_id,
        patient_name=patient.display_name,
        tier=tier_label(tier),
        as_of_date=result.get("asOfDate"),
        pack_name=pack.name,
        pack_version=pack.version,
        score=_number(result.get("score")),
        rules_score=_number(result.get("rulesScore")),
        statement=_statement(tier),
        top_evidence=top,
        evidence_against=EvidenceAgainstSection(
            statement=statement_against, items=items_against, counter_evidence=against
        ),
        evidence_against_statement=statement_against,
        evidence_against_items=items_against,
        conflicting_label_items=label_items,
        plain_statements=plain_statements(label_items, items_against, rows),
        conflicting_labels=[
            *(f"{c.label} ({c.date})" if c.date else c.label for c in label_items),
            *conflicting_labels(pack, result),
        ],
        criteria=parsed,
        asas=asas,
        named_alternatives=[str(n) for n in result.get("namedAlternatives") or []],
        look_alikes=looks,
        alternatives=alternatives,
        workup=workup,
        workup_reasoning=reasoning,
        workup_items=workup_list,
        suggested_workup=workup_list,
        what_we_need=needs if insufficient else [],
    )


ONSET_QUESTION = "onset-after-delivery"


def _attach_claim_fills(
    session: Session, patient: Patient, result: dict[str, Any], as_of: str | None
) -> None:
    """Pharmacy claim lines for NSAIDs back the NSAID response signal, listed first."""
    signal = next(
        (s for s in result.get("detectedSignals") or [] if s.key == "nsaid-response"), None
    )
    if signal is None:
        return
    lines = session.scalars(
        select(ClaimLine).where(ClaimLine.patient_id == patient.id).order_by(ClaimLine.service_date)
    ).all()
    links = [
        SourceLink(tag=_tag("claim"), source_type="claim", source_ref_id=c.id)
        for c in lines
        if (as_of is None or (c.service_date and c.service_date.isoformat() <= as_of))
        and any(n in str(code).lower() for code in c.procedure_codes or [] for n in NSAID_NAMES)
    ]
    if links:
        signal.source_links = [*links, *signal.source_links]
        signal.tag = _tag("claim")


def _prefer_intake_source(
    session: Session, patient: Patient, card: CaseSummaryCard, as_of: date | None
) -> None:
    """The onset item opens the patient's own intake answer when she gave one."""
    answer = session.scalars(
        select(IntakeAnswer)
        .where(IntakeAnswer.patient_id == patient.id, IntakeAnswer.question_id == ONSET_QUESTION)
        .order_by(IntakeAnswer.answered_at.desc())
    ).first()
    if answer is None or (as_of and answer.answered_at.date() > as_of):
        return
    for item in card.evidence_against_items:
        if item.key == "postpartum_onset":
            link = SourceLink(tag=_tag("intake"), source_type="intake", source_ref_id=answer.id)
            item.source_links = [link, *item.source_links]
            item.source_type, item.source_ref_id = "intake", answer.id
            item.source_tag = link.tag
            item.date = answer.answered_at.date().isoformat()


def apply_outcomes(session: Session, patient: Patient, card: CaseSummaryCard) -> None:
    """Show the latest recorded workup outcome: its tier and reason, and the tier history."""
    rows = outcome_history(session, patient)
    if not rows:
        return
    latest = rows[-1]
    card.tier = latest.tier
    card.tier_reason = latest.reason
    card.previous_tier = latest.previous_tier
    card.tier_history = [rows[0].previous_tier, *(r.tier for r in rows)]
    card.workup_outcome = to_read(latest, patient.dataset_patient_id, author_email(session, latest))


def build_case_summary(
    session: Session, patient: Patient, pack: Pack, as_of: date | None
) -> CaseSummaryCard:
    """Scores the patient as of the date and assembles the page.

    Without a date the summary is as of the last scoring; a patient never scored is read on all
    its data and the card states the latest date in the history as its as-of date.
    """
    stored = stored_scoring(session, patient, pack)
    if as_of is None and stored is not None:
        as_of = stored[0]
    result = score_patient(session, patient, pack, as_of)
    if result.get("asOfDate") is None:
        days = history_dates(session, patient)
        if days:
            result["asOfDate"] = days[-1].isoformat()
    attach_source_refs(session, patient, result)
    _attach_claim_fills(session, patient, result, result.get("asOfDate") if as_of else None)
    criteria = stored[1] if stored is not None and stored[0] == as_of else None
    card = assemble(
        pack,
        patient,
        result,
        criteria,
        _records(session, patient, result.get("asOfDate") if as_of else None),
    )
    _prefer_intake_source(session, patient, card, as_of)
    apply_outcomes(session, patient, card)
    card.imaging_findings = [
        ImagingFindingItem(
            sentence=f.sentence,
            date=f.report_date.isoformat() if f.report_date else None,
            modality=f.modality,
            phrase=f.phrase,
            source_type="finding",
            source_ref_id=f.id,
            source_links=[SourceLink(tag="Record", source_type="finding", source_ref_id=f.id)],
        )
        for f in patient_findings(session, patient)
    ]
    session.commit()
    return card
