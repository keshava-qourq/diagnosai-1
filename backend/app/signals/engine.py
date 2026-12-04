"""Run every detector as of a date; each signal appears once."""

from datetime import date

from sqlalchemy.orm import Session

from app.models import Patient
from app.schemas import DetectedSignal
from app.signals.base import Evidence, load_evidence
from app.signals.care_seeking import detect_care_seeking
from app.signals.diagnosis import detect_back_pain, detect_diagnosis_signals
from app.signals.intake import detect_intake
from app.signals.labs import detect_labs
from app.signals.medication import detect_nsaid_response

DETECTORS = (
    detect_back_pain,
    detect_diagnosis_signals,
    detect_nsaid_response,
    detect_labs,
    detect_care_seeking,
    detect_intake,
)


def run_detectors(evidence: Evidence) -> list[DetectedSignal]:
    seen: dict[str, DetectedSignal] = {}
    for detector in DETECTORS:
        for signal in detector(evidence):
            seen.setdefault(signal.key, signal)
    return sorted(seen.values(), key=lambda s: s.key)


def detect_signals(session: Session, patient: Patient, as_of: date | None) -> list[DetectedSignal]:
    return run_detectors(load_evidence(session, patient, as_of))
