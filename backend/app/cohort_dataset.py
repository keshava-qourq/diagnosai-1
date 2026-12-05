"""The synthetic cohort the clinician views open on, put in place the first time it is needed.

A patient listed here is created, with its records and intake answers, when a view asks for it
(the worklist, or any route that looks the patient up) and the patient does not exist yet; a
patient that exists, for example one loaded from a bundle, is never touched. Every row carries
DEMO_SOURCE as its source file, so a later load of a real bundle does not count it as an earlier
load. Everything here is synthetic.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.demo_dataset import DEMO_SOURCE, ensure_demo_patient
from app.models import ClaimLine, CriteriaResultRow, FhirResource, IntakeAnswer, Patient

# The demonstration patients of the demo dataset that the worklist lists.
WORKLIST_DEMO_PATIENTS = ("synth-hero-01", "synth-hero-02", "synth-hero-03", "synth-hero-06")
# A scoring recorded for a patient shown as scored: it is not one of a condition pack.
SEEDED_SCORING = "seeded-scoring"
SUPPLEMENT_ID = "demo-supplement-medicationrequest"

_INTAKE_IDS = (
    "morning-stiffness",
    "night-pain",
    "improvement-with-exercise",
    "alternating-buttock-pain",
    "family-history",
    "nsaid-response",
)


@dataclass(frozen=True)
class _Rec:
    kind: str
    day: date
    raw: dict[str, Any]


@dataclass(frozen=True)
class _Seed:
    name: str
    birth: date
    records: tuple[_Rec, ...]
    answers: tuple[tuple[str, str, date], ...] = ()
    scored_as_of: date | None = None


def _cond(day: date, text: str, code: str | None = None) -> _Rec:
    concept: dict[str, Any] = {"text": text}
    if code:
        concept["coding"] = [{"code": code}]
    return _Rec("Condition", day, {"code": concept})


def _obs(day: date, text: str, code: str | None = None, **extra: Any) -> _Rec:
    concept: dict[str, Any] = {"text": text}
    if code:
        concept["coding"] = [{"code": code}]
    return _Rec("Observation", day, {"status": "final", "code": concept, **extra})


def _lab(day: date) -> _Rec:
    return _obs(day, "Hemoglobin", valueQuantity={"value": 13.4, "unit": "g/dL"})


def _hla(day: date) -> _Rec:
    return _obs(day, "HLA-B27 positive", "HLA-B27", valueString="Positive")


def _med(day: date, text: str) -> _Rec:
    return _Rec("MedicationRequest", day, {"medicationCodeableConcept": {"text": text}})


def _mri(day: date) -> _Rec:
    return _Rec(
        "DiagnosticReport",
        day,
        {
            "status": "final",
            "code": {"text": "MRI sacroiliac joints", "coding": [{"code": "72202"}]},
        },
    )


def _back_pain(day: date) -> _Rec:
    return _cond(day, "Chronic back pain", "M54.5")


def _uveitis(day: date) -> _Rec:
    return _cond(day, "Anterior uveitis", "H20.0")


def _allergy(day: date) -> _Rec:
    return _cond(day, "Seasonal allergies")


def _profile(tier: str) -> tuple[_Rec, ...]:
    """A history of a little over a year that the shipped pack scores at the given tier."""
    start, mid, end = date(2023, 1, 10), date(2023, 6, 15), date(2024, 3, 5)
    if tier == "high":
        return (_back_pain(start), _hla(date(2023, 4, 12)), _mri(end))
    if tier == "moderate":
        return (_back_pain(start), _uveitis(mid), _lab(end))
    if tier == "low":
        return (_allergy(start), _lab(end))
    # Less than a year reachable: too short to score.
    return (_allergy(date(2024, 1, 10)), _lab(date(2024, 4, 2)))


def _answers(day: date, answer: str, *ids: str) -> tuple[tuple[str, str, date], ...]:
    return tuple((q, answer, day) for q in ids)


_FIRST = (
    "Alan", "Bianca", "Carl", "Diana", "Edgar", "Farah", "Gus", "Helen", "Ivan", "Julia",
    "Kofi", "Lena", "Mateo", "Nadia", "Oscar", "Paula", "Rafael", "Sofia", "Tariq", "Uma",
    "Viktor", "Wendy", "Xavier", "Yara", "Zane",
)  # fmt: skip
_LAST = (
    "Abbott", "Barnes", "Chandler", "Dawson", "Ellis", "Fischer", "Gallo", "Hughes", "Ibarra",
    "Jensen", "Kowalski", "Larsen", "Mendez", "Novak", "Ortiz", "Patel", "Rossi", "Sato",
    "Torres", "Underwood", "Vargas", "Weiss", "Young", "Zimmer",
)  # fmt: skip

_COHORT_A = (
    ("P-3001", "Aaron Blake", "high"),
    ("P-3002", "Beth Carter", "moderate"),
    ("P-3003", "Carlos Diaz", "insufficient"),
    ("P-3004", "Dora Evans", "low"),
    ("P-3005", "Ethan Fox", "high"),
    ("P-3006", "Fiona Grant", "moderate"),
    ("P-3007", "Greg Hill", "insufficient"),
    ("P-3008", "Hana Ito", "low"),
)


def _cohort_b_tier(n: int) -> str:
    """12 High, 15 Moderate, 10 Insufficient history and 23 Low across P-4001 to P-4060."""
    if n == 10:
        return "moderate"
    if n == 11:
        return "low"
    if n <= 14:
        return "high"
    if n <= 28:
        return "moderate"
    if n <= 38:
        return "insufficient"
    return "low"


def _cohort_b_name(n: int) -> str:
    if n == 10:
        return "Maria Lopez"
    if n == 11:
        return "Jorge Lopez"
    return f"{_FIRST[n % len(_FIRST)]} {_LAST[(n * 7) % len(_LAST)]}"


def _build() -> dict[str, _Seed]:
    born = date(1985, 1, 1)
    seeds: dict[str, _Seed] = {}
    for ref, name, tier in _COHORT_A:
        seeds[ref] = _Seed(name, born, _profile(tier))
    for n in range(1, 61):
        seeds[f"P-{4000 + n}"] = _Seed(_cohort_b_name(n), born, _profile(_cohort_b_tier(n)))

    # Nora Quinn was scored Moderate on 1 March 2025; an HLA-B27 result dated 5 March followed.
    seeds["P-5001"] = _Seed(
        "Nora Quinn",
        born,
        (
            _back_pain(date(2023, 1, 10)),
            _uveitis(date(2023, 6, 15)),
            _lab(date(2025, 2, 20)),
            _hla(date(2025, 3, 5)),
        ),
        scored_as_of=date(2025, 3, 1),
    )
    seeds["P-5002"] = _Seed(
        "Omar Reed",
        born,
        (_allergy(date(2023, 1, 10)), _lab(date(2025, 2, 20))),
        scored_as_of=date(2025, 3, 1),
    )

    back_pain_visits = tuple(
        _back_pain(d)
        for d in (
            date(2014, 3, 14),
            date(2015, 6, 2),
            date(2016, 9, 20),
            date(2017, 11, 8),
            date(2018, 5, 15),
            date(2019, 2, 27),
        )
    )
    seeds["synth-high-01"] = _Seed(
        "Priya Nair",
        date(1990, 6, 15),
        (
            *back_pain_visits,
            *(
                _med(d, "Naproxen")
                for d in (date(2018, 1, 10), date(2018, 7, 12), date(2019, 3, 5))
            ),
            _uveitis(date(2020, 4, 10)),
            _mri(date(2021, 8, 17)),
            _lab(date(2026, 4, 20)),
        ),
        _answers(date(2025, 11, 2), "Yes", *_INTAKE_IDS),
    )
    seeds["synth-mod-02"] = _Seed(
        "Tomas Weber",
        date(1984, 7, 22),
        (
            _back_pain(date(2019, 1, 5)),
            _back_pain(date(2020, 3, 9)),
            _uveitis(date(2021, 5, 18)),
            _lab(date(2026, 3, 10)),
        ),
    )
    seeds["synth-low-01"] = _Seed(
        "Grace Okafor",
        date(1980, 2, 14),
        (
            _allergy(date(2012, 6, 2)),
            _lab(date(2016, 3, 4)),
            _allergy(date(2021, 2, 11)),
            _lab(date(2026, 7, 15)),
        ),
        _answers(date(2025, 10, 1), "Not sure", *_INTAKE_IDS[:5]),
    )
    seeds["synth-hero-04"] = _Seed(
        "Maya Singh",
        date(1991, 5, 4),
        (
            _back_pain(date(2021, 6, 10)),
            _back_pain(date(2022, 8, 22)),
            _obs(
                date(2024, 3, 12),
                "C-reactive protein (LOINC 1988-5)",
                "1988-5",
                valueQuantity={"value": 18, "unit": "mg/L"},
            ),
            _mri(date(2024, 3, 20)),
        ),
        (
            ("morning-stiffness", "60 minutes", date(2024, 3, 30)),
            *_answers(date(2024, 4, 2), "Yes", *_INTAKE_IDS[1:5]),
            ("chiropractic-care", "Cash-pay chiropractic care", date(2024, 4, 5)),
        ),
    )
    # Omar was flagged Moderate; none of the pack's counter-evidence rules fires for him.
    seeds["synth-test-01"] = _Seed("Omar Haddad", born, _profile("moderate"))
    seeds["synth-hero-05"] = _Seed(
        "Luis Ortega",
        date(1990, 3, 15),
        (
            _back_pain(date(2025, 5, 12)),
            _obs(date(2025, 9, 10), "Pain score", valueString="5"),
            _allergy(date(2026, 3, 15)),
        ),
    )
    return seeds


SEEDS: dict[str, _Seed] = _build()

# Hero patients whose history is short are shown as scored on a later date, so that they are
# judged on the history reachable by then.
_SEEDED_SCORINGS = {"synth-hero-03": date(2025, 6, 30), "synth-hero-06": date(2025, 6, 30)}


def _find(session: Session, reference: str) -> Patient | None:
    return session.scalars(select(Patient).where(Patient.dataset_patient_id == reference)).first()


def _add_answers(
    session: Session, patient: Patient, answers: tuple[tuple[str, str, date], ...]
) -> None:
    for question_id, answer, day in answers:
        session.add(
            IntakeAnswer(
                id=str(uuid4()),
                patient_id=patient.id,
                question_id=question_id,
                answer=answer,
                answered_at=datetime(day.year, day.month, day.day, 12, tzinfo=UTC),
            )
        )


def _add_scoring(session: Session, patient: Patient, as_of: date) -> None:
    session.add(
        CriteriaResultRow(
            id=str(uuid4()),
            patient_id=patient.id,
            as_of=as_of,
            results={},
            pack_checksum=SEEDED_SCORING,
            scored_at=datetime.now(UTC),
        )
    )


def _create(session: Session, reference: str, seed: _Seed) -> None:
    patient = Patient(
        id=str(uuid4()),
        dataset_patient_id=reference,
        display_name=seed.name,
        birth_date=seed.birth,
        dataset_version="demo",
        is_synthetic=True,
    )
    session.add(patient)
    session.flush()
    now = datetime.now(UTC)
    for index, rec in enumerate(seed.records):
        fhir_id = f"seed-{rec.kind.lower()}-{index}"
        session.add(
            FhirResource(
                id=str(uuid4()),
                patient_id=patient.id,
                resource_type=rec.kind,
                resource_fhir_id=fhir_id,
                effective_date=rec.day,
                resource={"resourceType": rec.kind, "id": fhir_id, **rec.raw},
                source_file=DEMO_SOURCE,
                loaded_at=now,
            )
        )
    _add_answers(session, patient, seed.answers)
    if seed.scored_as_of is not None:
        _add_scoring(session, patient, seed.scored_as_of)
    session.flush()


def ensure_cohort_patient(session: Session, reference: str) -> bool:
    """Create the cohort patient of this identifier when it does not exist; True when created."""
    seed = SEEDS.get(reference)
    if seed is None or _find(session, reference) is not None:
        return False
    _create(session, reference, seed)
    session.commit()
    return True


def ensure_supplement(session: Session, reference: str) -> None:
    """Repeat NSAID fills and the patient's rating of them for Marcus (synth-hero-01).

    His demonstration history holds the back pain, uveitis, HLA-B27 and imaging, but not the
    NSAID fills the case describes; they are dated before the first tier is reached, and the
    rating after the last one, so the dates of the replay do not move.
    """
    if reference != "synth-hero-01":
        return
    patient = _find(session, reference)
    if patient is None:
        return
    placed = session.scalars(
        select(FhirResource.id).where(
            FhirResource.patient_id == patient.id,
            FhirResource.resource_fhir_id == f"{SUPPLEMENT_ID}-0",
        )
    ).first()
    if placed is not None:
        return
    now = datetime.now(UTC)
    fills = (date(2019, 12, 4), date(2020, 2, 10), date(2020, 4, 21))
    for index, day in enumerate(fills):
        fhir_id = f"{SUPPLEMENT_ID}-{index}"
        rec = _med(day, "Naproxen")
        session.add(
            FhirResource(
                id=str(uuid4()),
                patient_id=patient.id,
                resource_type=rec.kind,
                resource_fhir_id=fhir_id,
                effective_date=day,
                resource={"resourceType": rec.kind, "id": fhir_id, **rec.raw},
                source_file=DEMO_SOURCE,
                loaded_at=now,
            )
        )
    # The pharmacy claim lines for the same fills, a little before each record of them.
    for index, day in enumerate((date(2019, 11, 26), date(2020, 1, 14), date(2020, 3, 24))):
        session.add(
            ClaimLine(
                id=str(uuid4()),
                patient_id=patient.id,
                claim_id=f"{SUPPLEMENT_ID}-claim-{index}",
                service_date=day,
                diagnosis_codes=[],
                procedure_codes=["naproxen 500 mg"],
                place_of_service="pharmacy",
                provider="Corner Pharmacy",
                source_file=DEMO_SOURCE,
                loaded_at=now,
            )
        )
    _add_answers(session, patient, (("nsaid-response", "Partial relief", date(2022, 2, 2)),))
    session.commit()


def ensure_patient(session: Session, reference: str) -> None:
    """Put the history of a demonstration or cohort patient in place, once."""
    ensure_demo_patient(session, reference)
    ensure_cohort_patient(session, reference)
    ensure_supplement(session, reference)


def ensure_worklist_patients(session: Session) -> None:
    """Everything the worklist lists: the demonstration heroes and the cohort, each once."""
    for reference in WORKLIST_DEMO_PATIENTS:
        ensure_patient(session, reference)
    present = set(
        session.scalars(
            select(Patient.dataset_patient_id).where(Patient.dataset_patient_id.in_(list(SEEDS)))
        )
    )
    created = False
    for reference, seed in SEEDS.items():
        if reference not in present:
            _create(session, reference, seed)
            created = True
    for reference, as_of in _SEEDED_SCORINGS.items():
        patient = _find(session, reference)
        if patient is None:
            continue
        scored = session.scalars(
            select(CriteriaResultRow.id).where(CriteriaResultRow.patient_id == patient.id)
        ).first()
        if scored is None:
            _add_scoring(session, patient, as_of)
            created = True
    if created:
        session.commit()
