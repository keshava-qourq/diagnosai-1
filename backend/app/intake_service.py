"""The configured symptom intake: question set, progress, and saving one answer."""

from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import IntakeAnswer, Patient
from app.schemas import IntakeProgress, IntakeQuestion

UNKNOWN_ANSWER = "Not sure"

INTAKE_SET: tuple[IntakeQuestion, ...] = (
    IntakeQuestion(
        question_id="morning-stiffness",
        text="How long does your morning stiffness last?",
        why_we_ask="Stiffness that lasts more than half an hour is typical of inflammatory back pain.",
        answer_type="duration",
        options=["Under 30 minutes", "30 to 60 minutes", "Over 60 minutes", "None"],
    ),
    IntakeQuestion(
        question_id="night-pain",
        text="Does back pain wake you in the second half of the night?",
        why_we_ask="Pain at night that eases on getting up points to inflammation.",
        answer_type="yes_no",
        options=["Yes", "No"],
    ),
    IntakeQuestion(
        question_id="improvement-with-exercise",
        text="Is your pain better with exercise or with rest?",
        why_we_ask="Inflammatory pain usually improves with movement, not with rest.",
        answer_type="choice",
        options=["Better with exercise", "Better with rest", "Both", "Neither"],
    ),
    IntakeQuestion(
        question_id="alternating-buttock-pain",
        text="Does your pain alternate from one buttock to the other?",
        why_we_ask="Pain that switches sides is a sign linked to the sacroiliac joints.",
        answer_type="yes_no",
        options=["Yes", "No"],
    ),
    IntakeQuestion(
        question_id="nsaid-response",
        text="How did you respond to anti-inflammatory medicines such as naproxen?",
        why_we_ask="A good response to these medicines is common in inflammatory back pain.",
        answer_type="choice",
        options=["Good relief", "Some relief", "No relief", "Never taken them"],
    ),
    IntakeQuestion(
        question_id="family-history",
        text="Does anyone in your family have axSpA, uveitis, psoriasis or IBD?",
        why_we_ask="These conditions run in families and are linked to spondyloarthritis.",
        answer_type="text",
    ),
    IntakeQuestion(
        question_id="body-map",
        text="Which areas of your body are affected?",
        why_we_ask="Where it hurts helps show whether the spine and pelvis are involved.",
        answer_type="body_map",
        options=[
            "Neck",
            "Upper back",
            "Lower back",
            "Left buttock",
            "Right buttock",
            "Hips",
            "Heels",
            "Other joints",
        ],
    ),
)


def find_question(question_id: str) -> IntakeQuestion | None:
    return next((q for q in INTAKE_SET if q.question_id == question_id), None)


def answered_ids(session: Session, patient: Patient) -> set[str]:
    rows = session.scalars(
        select(IntakeAnswer.question_id).where(IntakeAnswer.patient_id == patient.id)
    )
    return set(rows)


def build_progress(answered: set[str]) -> IntakeProgress:
    total = len(INTAKE_SET)
    done = sum(1 for q in INTAKE_SET if q.question_id in answered)
    return IntakeProgress(
        position=min(done + 1, total), answered=done, remaining=total - done, total=total
    )


def next_unanswered(answered: set[str]) -> IntakeQuestion | None:
    return next((q for q in INTAKE_SET if q.question_id not in answered), None)


def answer_text(
    question: IntakeQuestion, answer: str | None, unknown: bool, areas: list[str]
) -> str | None:
    """The text to store, or None when no answer was given."""
    if unknown:
        return UNKNOWN_ANSWER
    if question.answer_type == "body_map":
        cleaned = [a.strip() for a in areas if a.strip()]
        if not cleaned and answer and answer.strip():
            return answer.strip()
        return ", ".join(cleaned) or None
    text = (answer or "").strip()
    return text or None


def save_answer(session: Session, patient: Patient, question_id: str, text: str) -> IntakeAnswer:
    """Store the answer; answering a question again replaces the earlier answer."""
    row = session.scalars(
        select(IntakeAnswer).where(
            IntakeAnswer.patient_id == patient.id, IntakeAnswer.question_id == question_id
        )
    ).first()
    now = datetime.now(UTC)
    if row is None:
        row = IntakeAnswer(
            id=str(uuid4()),
            patient_id=patient.id,
            question_id=question_id,
            answer=text,
            answered_at=now,
        )
        session.add(row)
    else:
        row.answer = text
        row.answered_at = now
    session.flush()
    return row
