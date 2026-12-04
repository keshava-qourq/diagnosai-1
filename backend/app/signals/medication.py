"""The NSAID response signal: repeat requests or fills plus the patient's rating."""

from app.schemas import DetectedSignal
from app.signals.base import Evidence, make_signal

NSAID_NAMES = (
    "nsaid",
    "ibuprofen",
    "naproxen",
    "diclofenac",
    "celecoxib",
    "etoricoxib",
    "meloxicam",
    "indomethacin",
)
MEDICATION_TYPES = ("MedicationRequest", "MedicationDispense", "MedicationStatement")


def detect_nsaid_response(evidence: Evidence) -> list[DetectedSignal]:
    fills = [
        r
        for r in evidence.records
        if r.kind in MEDICATION_TYPES and any(n in r.description.lower() for n in NSAID_NAMES)
    ]
    ratings = [a for a in evidence.answers if "nsaid" in (a.question_id or "").lower()]
    if len(fills) < 2 or not ratings:
        return []
    rating = ratings[-1]
    return [
        make_signal(
            "nsaid-response",
            "NSAID response",
            "treatment-response",
            [*fills, rating],
            question=rating.question_id,
            answer=rating.answer,
        )
    ]
