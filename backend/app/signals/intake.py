"""Patient-reported signals: each answered intake item, tagged 'You told us'."""

from app.schemas import DetectedSignal
from app.signals.base import Evidence, make_signal

# question id -> signal name
INTAKE_SIGNALS = {
    "morning-stiffness": "Morning stiffness duration",
    "night-pain": "Night pain",
    "improvement-with-exercise": "Improvement with exercise",
    "alternating-buttock-pain": "Alternating buttock pain",
    "family-history": "Family history",
}


def detect_intake(evidence: Evidence) -> list[DetectedSignal]:
    latest = {}
    for a in evidence.answers:  # oldest first, so the last answer wins
        if a.question_id in INTAKE_SIGNALS:
            latest[a.question_id] = a
    return [
        make_signal(
            f"intake-{qid}",
            INTAKE_SIGNALS[qid],
            "patient-reported",
            [a],
            question=qid,
            answer=a.answer,
        )
        for qid, a in sorted(latest.items())
    ]
