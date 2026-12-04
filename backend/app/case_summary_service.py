"""Builds the one-page case summary from a scoring result.

The wording is a consideration with its reasons, never a diagnosis, and the summary holds no
treatment, prescription, test order, appointment or billing action.
"""

import re
from datetime import date
from typing import Any

from sqlalchemy.orm import Session

from app.case_summary_models import CardEvidenceItem, CaseSummaryCard, ImagingFindingItem
from app.condition_pack.schema import Pack
from app.criteria_service import stored_scoring
from app.evidence_service import attach_source_refs
from app.imaging_extraction import patient_findings
from app.models import Patient
from app.replay_service import history_dates
from app.schemas import (
    CounterEvidenceRule,
    CriteriaResults,
    DetectedSignal,
    LookAlike,
    SourceLink,
)
from app.services import INSUFFICIENT_TIER, SYNTHETIC_LABEL, score_patient
from app.signals.base import TAGS

MAX_TOP_EVIDENCE = 5
NO_EVIDENCE_AGAINST = "No evidence against was found in the records reviewed."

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
    ranked.sort(key=lambda r: (-r[0], r[1].date is None, r[1].date or "", r[1].name))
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
    return CaseSummaryCard(
        label=SYNTHETIC_LABEL,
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
        evidence_against=against,
        evidence_against_statement=(
            f"{len(against)} item(s) weigh against the consideration."
            if against
            else NO_EVIDENCE_AGAINST
        ),
        conflicting_labels=conflicting_labels(pack, result),
        criteria=CriteriaResults.model_validate(raw_criteria) if raw_criteria else None,
        named_alternatives=[str(n) for n in result.get("namedAlternatives") or []],
        look_alikes=looks,
        workup=workup,
        workup_reasoning=reasoning,
        what_we_need=needs if insufficient else [],
    )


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
    criteria = stored[1] if stored is not None and stored[0] == as_of else None
    card = assemble(pack, patient, result, criteria)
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
