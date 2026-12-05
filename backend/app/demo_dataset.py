"""The demonstration patients P-1001 to P-1007 and the history each one opens with.

A demonstration patient's history (records, claim lines and intake answers) is put in place
the first time the patient's case is opened, and only once: its rows carry DEMO_SOURCE as
their source file, so a later load of a real bundle or claims file neither duplicates nor
counts it as an earlier load. Everything here is synthetic.
"""

from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ClaimLine, FhirResource, IntakeAnswer, Patient

DEMO_SOURCE = "demo-dataset"


@dataclass
class _Record:
    resource_type: str
    day: date
    raw: dict[str, Any]


@dataclass
class _Claim:
    day: date
    procedures: list[str]
    provider: str
    place: str
    diagnoses: list[str] = field(default_factory=list)


@dataclass
class _Answer:
    day: date
    question_id: str
    answer: str


@dataclass
class _Demo:
    name: str
    birth_date: date
    records: list[_Record] = field(default_factory=list)
    claims: list[_Claim] = field(default_factory=list)
    answers: list[_Answer] = field(default_factory=list)
    diagnosis_date: date | None = None


def _observation(day: date, text: str, **extra: Any) -> _Record:
    return _Record("Observation", day, {"status": "final", "code": {"text": text}, **extra})


def _encounter(day: date, text: str, provider: str) -> _Record:
    return _Record(
        "Encounter", day, {"description": text, "serviceProvider": {"display": provider}}
    )


def _spread(count: int, start: date, step: int, make: Any, label: str) -> list[_Record]:
    return [make(start + timedelta(days=step * i), f"{label} {i + 1}") for i in range(count)]


def _condition(day: date, text: str, code: str | None = None) -> _Record:
    concept: dict[str, Any] = {"text": text}
    if code:
        concept["coding"] = [{"code": code}]
    return _Record("Condition", day, {"code": concept})


def _medication(day: date, text: str) -> _Record:
    return _Record("MedicationRequest", day, {"medicationCodeableConcept": {"text": text}})


def _report(day: date, text: str) -> _Record:
    return _Record("DiagnosticReport", day, {"status": "final", "code": {"text": text}})


def _lab(day: date, text: str) -> _Record:
    return _observation(day, text)


def _p1004() -> list[_Record]:
    records: list[_Record] = []
    records += _spread(6, date(2014, 2, 1), 211, _lab, "Laboratory result")
    records += _spread(9, date(2014, 3, 3), 143, _condition, "Back pain episode")
    # One back pain episode carries the diagnosis code the pack scores (12 May 2023).
    records[-1] = _condition(date(2023, 5, 12), "Back pain episode 9", "M45.9")
    records += _spread(7, date(2014, 4, 5), 167, _condition, "Eye examination")
    records += _spread(10, date(2014, 5, 7), 109, _medication, "Prescription")
    records += _spread(8, date(2014, 6, 9), 157, _report, "Imaging study")
    return records


def _hero_daniel() -> _Demo:
    """Moderate is first reached on 14 Sep 2020 and High on 3 Mar 2021 (replay history).

    High is reached when a second uveitis episode (a code the pack scores) is recorded; no
    sacroiliac MRI is on record, so the workup still suggests one.
    """
    return _Demo(
        "Daniel",
        date(1985, 4, 12),
        records=[
            _condition(date(2019, 11, 20), "Back pain", "M54.5"),
            # Four more back-pain visits at other providers: six visits across three providers.
            # They carry no diagnosis code, so what the engine scores does not change.
            _encounter(date(2020, 2, 4), "Back pain visit", "Dr Moreno"),
            _encounter(date(2021, 5, 18), "Back pain visit", "Lakeside Clinic"),
            _encounter(date(2021, 9, 2), "Back pain visit", "Dr Moreno"),
            _encounter(date(2022, 2, 8), "Back pain visit", "Dr Hall"),
            # H20.00 is detected as uveitis but is not a code the pack scores.
            _condition(date(2020, 8, 5), "Uveitis", "H20.00"),
            _observation(
                date(2020, 9, 14),
                "HLA-B27 positive",
                code={"text": "HLA-B27 positive", "coding": [{"code": "HLA-B27"}]},
                valueString="Positive",
            ),
            _condition(date(2021, 3, 3), "Uveitis recurrence", "H20.0"),
            _observation(
                date(2021, 11, 9),
                "C-reactive protein (LOINC 1988-5)",
                code={
                    "text": "C-reactive protein (LOINC 1988-5)",
                    "coding": [{"code": "1988-5"}],
                },
                valueQuantity={"value": 18, "unit": "mg/L"},
            ),
            _observation(
                date(2022, 3, 14),
                "HLA-B27 positive",
                code={"text": "HLA-B27 positive", "coding": [{"code": "HLA-B27"}]},
                valueString="Positive",
            ),
        ],
        claims=[_Claim(date(2019, 2, 12), ["99213"], "Dr Hall", "office", ["M54.5"])],
        answers=[_Answer(date(2022, 1, 14), "night-pain", "Yes")],
        diagnosis_date=date(2023, 6, 10),
    )


def _hero_grace() -> _Demo:
    """Moderate is first reached on 2 Oct 2021; High never; no simulated diagnosis date."""
    return _Demo(
        "Priya",
        date(1990, 7, 3),
        records=[
            _condition(date(2019, 3, 1), "Back pain", "M54.5"),
            # Labels and results that conflict with the flag; no pack code, so scoring is as before.
            _condition(date(2019, 3, 14), "Fibromyalgia"),
            _condition(date(2020, 2, 10), "Heel pain"),
            _medication(date(2020, 3, 1), "Naproxen"),
            _condition(date(2020, 9, 2), "Anxiety"),
            _observation(date(2021, 5, 5), "HLA-B27 negative", valueString="Negative"),
            _observation(date(2021, 5, 5), "CRP", valueQuantity={"value": 3, "unit": "mg/L"}),
        ],
        claims=[_Claim(date(2021, 10, 2), ["92004"], "Dr Moreno", "office", ["H20.0"])],
        # Something she told us outside the symptom intake's question set, so the intake
        # itself still starts with no question answered.
        answers=[_Answer(date(2021, 11, 5), "physical-activity", "I walk most days")],
    )


def _hero_hannah() -> _Demo:
    """HLA-B27 and SI changes, but a postpartum, iliac-side-only pattern: Moderate at most."""
    return _Demo(
        "Hannah",
        date(1992, 2, 9),
        records=[
            _condition(date(2023, 9, 1), "Back pain, postpartum onset", "M54.5"),
            _condition(date(2023, 9, 2), "Family history of psoriasis"),
            _condition(date(2023, 10, 5), "Pain worse with standing"),
            _observation(
                date(2023, 11, 3),
                "HLA-B27 positive",
                code={"text": "HLA-B27 positive", "coding": [{"code": "HLA-B27"}]},
                valueString="Positive",
            ),
            _observation(date(2023, 11, 3), "Normal CRP", valueQuantity={"value": 3}),
            _Record(
                "DiagnosticReport",
                date(2024, 1, 10),
                {
                    "status": "final",
                    "code": {"text": "MRI SI joints: SI changes", "coding": [{"code": "72202"}]},
                },
            ),
            _Record(
                "DiagnosticReport",
                date(2023, 6, 9),
                {
                    "status": "final",
                    "code": {"text": "Pelvis imaging: iliac-side-only sclerosis"},
                    "conclusion": "Sclerosis is seen on the iliac side only, with no erosions.",
                },
            ),
            _report(date(2024, 1, 10), "Pelvis imaging: no erosions"),
        ],
        answers=[_Answer(date(2023, 9, 1), "onset-after-delivery", "Five months after delivery")],
    )


def _hero_dana() -> _Demo:
    """Widespread pain, poor sleep, normal labs, poor NSAID response: Moderate at most."""
    return _Demo(
        "Dana",
        date(1980, 6, 21),
        records=[
            _condition(date(2023, 6, 1), "Back pain", "M54.5"),
            _condition(date(2023, 6, 2), "Widespread pain"),
            _condition(date(2023, 7, 14), "Poor sleep"),
            _medication(date(2023, 8, 1), "Naproxen"),
            _condition(date(2023, 10, 2), "Poor NSAID response"),
            _observation(date(2023, 11, 3), "Normal labs"),
        ],
    )


def _hero_maya() -> _Demo:
    """Maya has a valid invite link and has not started the symptom intake.

    The one thing on file from her is the cash-pay care she mentioned; it is not one of the
    intake's questions, so every intake question is still unanswered.
    """
    return _Demo(
        "Maya Singh",
        date(1991, 5, 4),
        records=[
            _condition(date(2021, 6, 10), "Chronic back pain", "M54.5"),
            _condition(date(2022, 8, 22), "Chronic back pain", "M54.5"),
            _observation(
                date(2024, 3, 12),
                "C-reactive protein (LOINC 1988-5)",
                code={
                    "text": "C-reactive protein (LOINC 1988-5)",
                    "coding": [{"code": "1988-5"}],
                },
                valueQuantity={"value": 18, "unit": "mg/L"},
            ),
            _Record(
                "DiagnosticReport",
                date(2024, 3, 20),
                {
                    "status": "final",
                    "code": {"text": "MRI sacroiliac joints", "coding": [{"code": "72202"}]},
                },
            ),
        ],
        answers=[_Answer(date(2024, 4, 5), "chiropractic-care", "Cash-pay chiropractic care")],
    )


DEMO: dict[str, _Demo] = {
    "synth-hero-01": _hero_daniel(),
    "synth-hero-04": _hero_maya(),
    "synth-hero-02": _hero_grace(),
    "synth-hero-03": _hero_hannah(),
    "synth-hero-06": _hero_dana(),
    "P-1001": _Demo(
        "Jane Doe",
        date(1984, 2, 14),
        records=[
            _condition(date(2019, 10, 1), "Inflammatory back pain"),
            _observation(date(2020, 11, 5), "Erythrocyte sedimentation rate"),
            _medication(date(2022, 1, 9), "Naproxen"),
            _encounter(date(2022, 5, 5), "Physiotherapy visit", "Harbour Physio"),
            _observation(date(2022, 6, 14), "CRP", valueQuantity={"value": 18, "unit": "mg/L"}),
        ],
        claims=[
            _Claim(date(2021, 2, 20), ["72202"], "Radiology Partners", "imaging centre", ["M45.9"]),
            _Claim(date(2022, 5, 5), ["97110"], "Harbour Physio", "clinic"),
            _Claim(date(2023, 2, 2), ["72148"], "Lakeside Imaging", "imaging centre"),
        ],
        answers=[_Answer(date(2023, 6, 2), "night-pain", "Yes")],
    ),
    "P-1002": _Demo(
        "Sam Rivera",
        date(1979, 8, 2),
        records=[
            _condition(date(2019, 2, 1), "Inflammatory back pain", "M54.5"),
            _encounter(date(2019, 3, 14), "Back pain consultation", "Dr Hall"),
        ],
        claims=[_Claim(date(2019, 3, 14), ["99213"], "Dr Hall", "office", ["M45.9", "M45.0"])],
        answers=[_Answer(date(2023, 6, 2), "night-pain", "Yes")],
    ),
    "P-1003": _Demo(
        "Lee Morgan",
        date(1990, 1, 9),
        records=[_encounter(date(2020, 7, 8), "Eye examination", "Dr Hall")],
        claims=[_Claim(date(2020, 7, 8), ["92004"], "Dr Moreno", "office")],
    ),
    "P-1004": _Demo("Robin Ellis", date(1975, 5, 20), records=_p1004()),
    "P-1005": _Demo(
        "Kai Tanaka",
        date(1988, 11, 30),
        records=[_encounter(date(2018, 4, 12), "Rheumatology consultation", "Dr Hall")],
        claims=[_Claim(date(2019, 8, 3), ["97110"], "Dr Moreno", "clinic")],
    ),
    "P-1006": _Demo(
        "Ari Novak",
        date(1982, 6, 17),
        records=[_encounter(date(2019, 3, 14), "Back pain consultation", "Dr Hall")],
        claims=[_Claim(date(2019, 3, 21), ["99213"], "Dr Hall", "office")],
    ),
    "P-1007": _Demo(
        "Dana Costa",
        date(1971, 9, 4),
        records=[
            *_spread(7, date(2016, 1, 10), 97, _medication, "Prescription"),
            *_spread(5, date(2016, 2, 12), 131, _lab, "Laboratory result"),
        ],
    ),
}


def ensure_demo_patient(session: Session, reference: str) -> None:
    """Put the demonstration history of this patient in place, once. Others are left alone."""
    demo = DEMO.get(reference)
    if demo is None:
        return
    patient = session.scalars(
        select(Patient).where(Patient.dataset_patient_id == reference)
    ).first()
    if patient is None:
        patient = Patient(
            id=str(uuid4()),
            dataset_patient_id=reference,
            display_name=demo.name,
            birth_date=demo.birth_date,
            dataset_version="demo",
            is_synthetic=True,
        )
        session.add(patient)
        session.flush()
    placed = session.scalars(
        select(FhirResource.id).where(
            FhirResource.patient_id == patient.id, FhirResource.source_file == DEMO_SOURCE
        )
    ).first()
    placed = (
        placed
        or session.scalars(
            select(ClaimLine.id).where(
                ClaimLine.patient_id == patient.id, ClaimLine.source_file == DEMO_SOURCE
            )
        ).first()
    )
    if placed is not None:
        return
    now = datetime.now(UTC)
    if demo.diagnosis_date is not None:
        session.add(
            FhirResource(
                id=str(uuid4()),
                patient_id=patient.id,
                resource_type="Patient",
                resource_fhir_id=f"demo-patient-{reference}",
                effective_date=None,
                resource={
                    "resourceType": "Patient",
                    "id": f"demo-patient-{reference}",
                    "simulatedDiagnosisDate": demo.diagnosis_date.isoformat(),
                },
                source_file=DEMO_SOURCE,
                loaded_at=now,
            )
        )
    for index, record in enumerate(demo.records):
        fhir_id = f"demo-{record.resource_type.lower()}-{index}"
        raw = {"resourceType": record.resource_type, "id": fhir_id, **record.raw}
        session.add(
            FhirResource(
                id=str(uuid4()),
                patient_id=patient.id,
                resource_type=record.resource_type,
                resource_fhir_id=fhir_id,
                effective_date=record.day,
                resource=raw,
                source_file=DEMO_SOURCE,
                loaded_at=now,
            )
        )
    for index, claim in enumerate(demo.claims):
        session.add(
            ClaimLine(
                id=str(uuid4()),
                patient_id=patient.id,
                claim_id=f"demo-claim-{index}",
                service_date=claim.day,
                diagnosis_codes=claim.diagnoses,
                procedure_codes=claim.procedures,
                place_of_service=claim.place,
                provider=claim.provider,
                source_file=DEMO_SOURCE,
                loaded_at=now,
            )
        )
    for answer in demo.answers:
        session.add(
            IntakeAnswer(
                id=str(uuid4()),
                patient_id=patient.id,
                question_id=answer.question_id,
                answer=answer.answer,
                answered_at=datetime(
                    answer.day.year, answer.day.month, answer.day.day, 12, tzinfo=UTC
                ),
            )
        )
    session.commit()
