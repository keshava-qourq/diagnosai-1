"""The backing services this application is configured to reach.

Each entry maps a service to the environment variable that addresses it. The value
comes from docker-compose.yml through .env.example, so the health check reports
what the running deployment can actually reach.
"""

import hashlib
import os
import secrets
from datetime import UTC, date, datetime, timedelta
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.condition_pack.schema import Pack
from app.counter_evidence_service import apply_caps, fired_rules
from app.models import AccessLink, ClaimLine, FhirResource, ModelScore, Patient

LINK_KINDS = ("invite", "share")
MAX_LINK_HOURS = 24 * 90
SHARE_LINK_HOURS = 24 * 7


class LinkNoLongerValid(Exception):
    """The link is unknown, altered, revoked or expired."""


def hash_link_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def issue_access_link(
    session: Session, *, patient: Patient, kind: str, expires_in_hours: int, user_id: str
) -> tuple[AccessLink, str]:
    """Make a link with a random token; only the token's digest is stored."""
    token = secrets.token_urlsafe(32)
    now = datetime.now(UTC)
    link = AccessLink(
        id=str(uuid4()),
        patient_id=patient.id,
        kind=kind,
        token_hash=hash_link_token(token),
        created_by=user_id,
        created_at=now,
        expires_at=now + timedelta(hours=expires_in_hours),
    )
    session.add(link)
    session.flush()
    return link, token


def revoke_access_link(session: Session, link: AccessLink) -> None:
    if link.revoked_at is None:
        link.revoked_at = datetime.now(UTC)
        session.flush()


def find_valid_link(session: Session, token: str) -> AccessLink:
    """The link for this exact token if it is not revoked or expired, else LinkNoLongerValid."""
    # populate_existing: the expiry or revocation may have been changed behind the session.
    link = session.scalar(
        select(AccessLink)
        .where(AccessLink.token_hash == hash_link_token(token))
        .execution_options(populate_existing=True)
    )
    if link is None or link.revoked_at is not None or link.expires_at <= datetime.now(UTC):
        raise LinkNoLongerValid
    return link


def open_access_link(session: Session, token: str) -> Patient:
    """The one patient the link was issued for, or LinkNoLongerValid."""
    link = find_valid_link(session, token)
    patient = session.get(Patient, link.patient_id)
    if patient is None:
        raise LinkNoLongerValid
    return patient


def find_patient(session: Session, reference: str) -> Patient | None:
    """A patient by its row id or by the dataset patient identifier (for example P-1001)."""
    patient = session.get(Patient, reference)
    if patient is None:
        patient = session.scalars(
            select(Patient).where(Patient.dataset_patient_id == reference)
        ).first()
    if patient is None:
        # local: the cohort dataset reads the models only, but keeps this module import-light
        from app.cohort_dataset import ensure_cohort_patient

        # A patient of the synthetic cohort is put in place the first time it is asked for.
        if ensure_cohort_patient(session, reference):
            patient = session.scalars(
                select(Patient).where(Patient.dataset_patient_id == reference)
            ).first()
    return patient


SYNTHETIC_LABEL = "Synthetic demonstration data: no real patient information is shown."

INTAKE_QUESTIONS = (
    {
        "questionId": "morning-stiffness",
        "text": "Morning stiffness lasting more than 30 minutes",
    },
    {
        "questionId": "night-pain",
        "text": "Does back pain wake you in the second half of the night?",
    },
    {
        "questionId": "improvement-with-exercise",
        "text": "Does exercise improve your back pain?",
    },
    {
        "questionId": "alternating-buttock-pain",
        "text": "Does your pain alternate from one buttock to the other?",
    },
    {
        "questionId": "family-history",
        "text": "Does anyone in your family have spondyloarthritis or psoriasis?",
    },
    {
        "questionId": "nsaid-response",
        "text": "How did you respond to anti-inflammatory medicines (NSAIDs such as naproxen)?",
    },
)

NSAID_QUESTION_ID = "nsaid-response"
# A question is asked last when the patient's records already mention its topic.
TOPIC_HINTS = {
    "morning-stiffness": "morning stiffness",
    "night-pain": "night pain",
    "family-history": "family history",
}


def pending_questions(
    session: Session, patient: Patient, answered: set[str]
) -> list[dict[str, str]]:
    """The unanswered intake questions in the order to ask them for this patient.

    The NSAID response question is asked only when the records show repeat NSAID requests,
    and then first. A question whose topic the records already mention is asked last, so
    the patient is first asked what the records do not already show.
    """
    from app.signals.medication import MEDICATION_TYPES, NSAID_NAMES  # local: import cycle

    items = patient_items(session, patient)
    summaries = [str(i["summary"]).lower() for i in items]
    nsaid_requests = sum(
        1
        for i in items
        if i["resourceType"] in MEDICATION_TYPES
        and any(n in str(i["summary"]).lower() for n in NSAID_NAMES)
    )
    first: list[dict[str, str]] = []
    middle: list[dict[str, str]] = []
    last: list[dict[str, str]] = []
    for q in INTAKE_QUESTIONS:
        qid = q["questionId"]
        if qid in answered:
            continue
        if qid == NSAID_QUESTION_ID:
            if nsaid_requests >= 2:
                first.append(q)
            continue
        hint = TOPIC_HINTS.get(qid)
        if hint and any(hint in s for s in summaries):
            last.append(q)
        else:
            middle.append(q)
    return [*first, *middle, *last]


def describe_resource(raw: dict) -> str:
    """A short human-readable line for a stored FHIR resource."""
    for field_name in ("code", "medicationCodeableConcept"):
        concept = raw.get(field_name)
        if isinstance(concept, dict) and concept.get("text"):
            return str(concept["text"])
    if raw.get("description"):
        return str(raw["description"])
    return str(raw.get("resourceType", "Resource"))


def patient_items(session: Session, patient: Patient) -> list[dict[str, str | None]]:
    """The patient's stored clinical items (not the Patient resource), oldest first."""
    rows = session.scalars(
        select(FhirResource).where(
            FhirResource.patient_id == patient.id, FhirResource.resource_type != "Patient"
        )
    ).all()
    ordered = sorted(rows, key=lambda r: (r.effective_date is None, r.effective_date, r.id))
    return [
        {
            "resourceType": r.resource_type,
            "date": r.effective_date.isoformat() if r.effective_date else None,
            "summary": describe_resource(r.resource),
        }
        for r in ordered
    ]


def _coding_codes(node: object) -> list[str]:
    """Every code found under a `coding` list anywhere in a FHIR resource."""
    found: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "coding" and isinstance(value, list):
                found += [str(c["code"]) for c in value if isinstance(c, dict) and c.get("code")]
            else:
                found += _coding_codes(value)
    elif isinstance(node, list):
        for item in node:
            found += _coding_codes(item)
    return found


def patient_codes(session: Session, patient: Patient) -> list[tuple[str, str, str | None]]:
    """(code, source, date) triples from the patient's records and claim lines."""
    triples: list[tuple[str, str, str | None]] = []
    for r in session.scalars(select(FhirResource).where(FhirResource.patient_id == patient.id)):
        day = r.effective_date.isoformat() if r.effective_date else None
        triples += [
            (c, f"record:{r.resource_type}/{r.resource_fhir_id}", day)
            for c in _coding_codes(r.resource)
        ]
    for line in session.scalars(select(ClaimLine).where(ClaimLine.patient_id == patient.id)):
        day = line.service_date.isoformat() if line.service_date else None
        codes = [*(line.diagnosis_codes or []), *(line.procedure_codes or [])]
        triples += [(str(c), f"claim:{line.claim_id or line.id}", day) for c in codes]
    return triples


def patient_texts(session: Session, patient: Patient) -> list[tuple[str, str, str | None]]:
    """(text, source, date) triples from the descriptions of the patient's records."""
    found: list[tuple[str, str, str | None]] = []
    for r in session.scalars(select(FhirResource).where(FhirResource.patient_id == patient.id)):
        day = r.effective_date.isoformat() if r.effective_date else None
        found.append((describe_resource(r.resource), f"record:{r.resource_type}/{r.id}", day))
    return found


def combine_scores(
    pack: Pack, rules_score: int, imported: ModelScore | None
) -> tuple[int, dict[str, object]]:
    """The final score and the combination note, using the pack's combination rule."""
    if imported is None:
        return rules_score, {
            "rule": None,
            "note": "No model score was available: the tier is produced from the rules alone.",
        }
    weight = pack.model_weight
    final = round(rules_score * (100 - weight) / 100 + imported.score * 100 * weight / 100)
    rule = (
        f"Combination rule: final score = rules score x {100 - weight}% "
        f"+ imported model score x 100 x {weight}% "
        f"(condition pack {pack.name} {pack.version})"
    )
    return final, {"rule": rule, "modelWeight": weight, "note": rule}


INSUFFICIENT_TIER = "Insufficient history"
LOW_TIER_NOTICE = "The absence of a flag is not a negative finding."


def missing_inputs(
    session: Session,
    patient: Patient,
    pack: Pack,
    as_of: date | None,
    triples: list[tuple[str, str, str | None]],
    texts: list[tuple[str, str, str | None]],
) -> list[str]:
    """What is missing when reachable history is below the pack's sufficiency threshold.

    Empty when the history is sufficient (or the pack sets no threshold).
    """
    # local: the timeline service imports this module
    from app.timeline_service import build_items, find_gaps, months_between

    if pack.sufficiency_months <= 0:
        return []
    items = build_items(session, patient)
    if as_of is not None:
        items = [i for i in items if i.date <= as_of.isoformat()]
    if not items and triples:
        # Only undated data exists: the length of the history cannot be measured, so it is
        # not judged insufficient on that account.
        return []
    if items:
        # Without a chosen date the history reaches as far as its latest item.
        end = as_of or date.fromisoformat(items[-1].date)
        reachable = months_between(date.fromisoformat(items[0].date), end)
        if reachable >= pack.sufficiency_months:
            return []
    needed: list[str] = []
    if not any("intake" in i.sources for i in items):
        needed.append("Completed symptom intake")
    gaps = find_gaps(items, patient.birth_date)
    if not items or any(g.kind == "unreachable_history" for g in gaps) or not gaps:
        needed.append("Records before the insurer change (before the earliest reachable date)")
    hla = set(pack.code_sets.get("hla_b27", ()))
    has_hla = any(c in hla for c, _, _ in triples)
    has_crp = any("crp" in t.lower() or "c-reactive" in t.lower() for t, _, _ in texts)
    if not (has_hla or has_crp):
        needed.append("A CRP or HLA-B27 result")
    if not needed:
        needed.append("Longer reachable history")
    return needed


def score_patient(
    session: Session, patient: Patient, pack: Pack, as_of: date | None = None
) -> dict[str, object]:
    """Score the patient with the pack's code sets, weights, thresholds and rules only.

    With `as_of`, only data dated on or before it is used.
    """
    # local: the signals import this module
    from app.criteria_service import evaluate_criteria
    from app.signals.base import load_evidence
    from app.signals.engine import detect_signals

    def in_time(day: str | None) -> bool:
        return as_of is None or (day is not None and day <= as_of.isoformat())

    triples = [t for t in patient_codes(session, patient) if in_time(t[2])]
    texts = [t for t in patient_texts(session, patient) if in_time(t[2])]

    def matches(code_set: str) -> list[dict[str, str | None]]:
        wanted = set(pack.code_sets.get(code_set, ()))
        return [{"code": c, "source": s, "date": d} for c, s, d in triples if c in wanted]

    def phrase_matches(phrase: str) -> list[dict[str, str | None]]:
        return [
            {"code": phrase, "source": s, "date": d}
            for t, s, d in texts
            if phrase and phrase in t.lower()
        ]

    score = 0
    signals = []
    for rule in pack.signals:
        evidence = phrase_matches(rule.phrase) if rule.phrase else matches(rule.code_set)
        if evidence:
            hits = len({e["code"] for e in evidence}) if rule.per_match else 1
            score += rule.points * hits
            signals.append(
                {
                    "id": rule.id,
                    "label": rule.label,
                    "weight": rule.points,
                    "matches": hits,
                    "evidence": evidence,
                }
            )
    fired_counter, fired_look = fired_rules(pack, triples, texts)
    for rule, _ in fired_counter:
        score -= rule.points
    score = max(score, 0)
    rules_score = score
    imported = session.scalars(
        select(ModelScore)
        .where(ModelScore.patient_id == patient.id)
        .order_by(ModelScore.loaded_at.desc())
    ).first()
    score, combination = combine_scores(pack, rules_score, imported)
    needed = missing_inputs(session, patient, pack, as_of, triples, texts)
    if needed:
        tier = INSUFFICIENT_TIER
    elif score >= pack.high_threshold:
        tier = "high"
    elif score >= pack.medium_threshold:
        tier = pack.medium_label
    else:
        tier = "low"
    tier_before = tier
    counter: list = []
    look_alikes: list = []
    if tier != INSUFFICIENT_TIER:
        tier, counter, look_alikes = apply_caps(pack, tier, fired_counter, fired_look)
    else:
        _, counter, look_alikes = apply_caps(pack, "low", fired_counter, fired_look)
    named = [
        str(entry["statement"]) for entry in look_alikes if entry["alternative"] != entry["name"]
    ]
    detected = detect_signals(session, patient, as_of)
    detected_evidence = [
        {
            "signal": s.key,
            "code": i.code,
            "date": i.date,
            "description": i.description,
            "sourceType": i.source_type,
            "sourceRefId": i.source_ref_id,
        }
        for s in detected
        for i in s.items
    ]
    return {
        "rulesFired": [
            {"id": s["id"], "label": s["label"], "weight": s["weight"]} for s in signals
        ],
        "tierBeforeCounterEvidence": tier_before,
        "namedAlternatives": named,
        "whatWeNeed": needed,
        "lowTierNotice": LOW_TIER_NOTICE if tier == "low" else None,
        "score": score,
        "rulesScore": rules_score,
        "modelScore": (
            {
                "score": imported.score,
                "modelName": imported.model_name,
                "modelVersion": imported.model_version,
            }
            if imported
            else None
        ),
        "combination": combination,
        "tier": tier,
        "signals": signals,
        "asOfDate": as_of.isoformat() if as_of else None,
        "detectedSignals": detected,
        "criteriaResults": evaluate_criteria(
            load_evidence(session, patient, as_of), pack
        ).model_dump(by_alias=True),
        "topEvidence": [
            *[{**e, "signal": s["id"]} for s in signals for e in s["evidence"]],
            *detected_evidence,
        ],
        "counterEvidence": counter,
        "lookAlikes": look_alikes,
        "workup": list(pack.workup_text),
        "pack": {"name": pack.name, "version": pack.version, "checksum": pack.checksum},
        "packName": pack.name,
        "packVersion": pack.version,
    }


SERVICES = {
    "redis-queue": "REDIS_URL",
}


def configured_services() -> dict[str, bool]:
    """Each service mapped to whether its connection variable is set."""
    return {name: bool(os.getenv(var)) for name, var in SERVICES.items()}
