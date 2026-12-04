"""Laboratory signals: CRP, ESR and HLA-B27 with value, units, reference range and date."""

from datetime import date
from typing import Any

from app.schemas import DetectedSignal
from app.signals.base import Evidence, Item, make_signal

# key, name, LOINC codes, text hints
LABS = (
    ("crp", "C-reactive protein (CRP)", ("1988-5",), ("c-reactive", "crp")),
    ("esr", "Erythrocyte sedimentation rate (ESR)", ("4537-7",), ("sedimentation", "esr")),
    ("hla-b27", "HLA-B27", ("53943-0",), ("hla-b27", "hla b27")),
)


def _value(raw: dict[str, Any]) -> tuple[str | None, str | None]:
    qty = raw.get("valueQuantity")
    if isinstance(qty, dict) and qty.get("value") is not None:
        return str(qty["value"]), qty.get("unit") or qty.get("code")
    if raw.get("valueString"):
        return str(raw["valueString"]), None
    concept = raw.get("valueCodeableConcept")
    if isinstance(concept, dict):
        text = concept.get("text") or next(
            (c.get("display") or c.get("code") for c in concept.get("coding", [])), None
        )
        if text:
            return str(text), None
    return None, None


def _range(raw: dict[str, Any], units: str | None) -> str | None:
    ranges = raw.get("referenceRange")
    if not (isinstance(ranges, list) and ranges and isinstance(ranges[0], dict)):
        return None
    first = ranges[0]
    if first.get("text"):
        return str(first["text"])
    low = (first.get("low") or {}).get("value")
    high = (first.get("high") or {}).get("value")
    if low is None and high is None:
        return None
    text = f"{'' if low is None else low}-{'' if high is None else high}"
    return f"{text} {units}" if units else text


def _is_lab(item: Item, codes: tuple[str, ...], hints: tuple[str, ...]) -> bool:
    if item.kind != "Observation":
        return False
    return any(c in codes for c in item.codes) or any(h in item.description.lower() for h in hints)


def detect_labs(evidence: Evidence) -> list[DetectedSignal]:
    found = []
    for key, name, codes, hints in LABS:
        results = [r for r in evidence.records if _is_lab(r, codes, hints)]
        if not results:
            continue
        latest = max(results, key=lambda r: (r.date is not None, r.date or date.min, r.ref_id))
        value, units = _value(latest.raw)
        found.append(
            make_signal(
                key,
                name,
                "laboratory",
                [latest],
                date_value=latest.date,
                value=value,
                units=units,
                reference_range=_range(latest.raw, units),
                result_date=latest.date.isoformat() if latest.date else None,
            )
        )
    return found
