"""Diagnosis-code signals from records and claims."""

from datetime import date

from app.schemas import DetectedSignal
from app.signals.base import Evidence, Item, make_signal, matching_code

BACK_PAIN = ("M54",)
ONSET_AGE = 45

# key, name, category, code prefixes
CODE_SIGNALS = (
    ("uveitis", "Uveitis", "extra-articular", ("H20.0",)),
    ("psoriasis", "Psoriasis", "extra-articular", ("L40",)),
    ("ibd", "Inflammatory bowel disease", "extra-articular", ("K50", "K51")),
    ("enthesitis", "Enthesitis", "peripheral", ("M76.6", "M72.2", "M25.5")),
)


def _age_on(birth: date, day: date) -> int:
    return day.year - birth.year - ((day.month, day.day) < (birth.month, birth.day))


def _all(evidence: Evidence) -> list[Item]:
    return [*evidence.records, *evidence.claims]


def detect_back_pain(evidence: Evidence) -> list[DetectedSignal]:
    """Back-pain codes recorded before age 45, across providers and data types."""
    if evidence.birth_date is None:
        return []
    hits: dict[str, str] = {}
    items = []
    for item in _all(evidence):
        code = matching_code(item, BACK_PAIN)
        if code and item.date and _age_on(evidence.birth_date, item.date) < ONSET_AGE:
            hits[item.ref_id] = code
            items.append(item)
    if not items:
        return []
    return [
        make_signal(
            "chronic-back-pain-onset-under-45",
            "Chronic back pain with onset under 45",
            "history",
            items,
            code_by_ref=hits,
        )
    ]


def detect_diagnosis_signals(evidence: Evidence) -> list[DetectedSignal]:
    """Each extra-articular or peripheral signal separately, linked to what matched."""
    found = []
    for key, name, category, prefixes in CODE_SIGNALS:
        hits: dict[str, str] = {}
        items = []
        for item in _all(evidence):
            code = matching_code(item, prefixes)
            if code:
                hits[item.ref_id] = code
                items.append(item)
        if items:
            found.append(make_signal(key, name, category, items, code_by_ref=hits))
    return found
