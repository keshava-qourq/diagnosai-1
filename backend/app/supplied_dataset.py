"""The supplied synthetic dataset files the dataset-loading documentation names.

A key that is found in neither BUNDLE_STORAGE_DIR nor the shipped sample folder is looked up
here, so a fresh deployment can follow the documented load order with the supplied files:

- hero-bundles.json: six FHIR R4 bundles, the hero personas synth-hero-01 to synth-hero-06.
- lookalike-bundles.json: 20 bundles, synth-lookalike-001 to synth-lookalike-020.
- claims-all.csv and model-scores.csv: claim lines and one score for each of the 26 patients.
- axspa-pack.yaml: the shipped condition pack.
- hero-bundles-malformed.json, claims-unmatched.csv, model-scores-malformed.csv: the same
  files with the one fault the documented errors describe.

A bundle file holds a JSON list of bundles. Everything here is synthetic.
"""

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

PACK_FILE = Path(__file__).resolve().parent / "condition_packs" / "axspa.yaml"
MODEL_NAME = "axspa-gbt"
MODEL_VERSION = "1.0"

Resource = dict[str, Any]

HEROES = (
    ("Marcus", "Webb", "1988-03-02"),
    ("Priya", "Shah", "1990-07-03"),
    ("Hannah", "Cole", "1992-02-09"),
    ("Maya", "Singh", "1991-05-04"),
    ("Luis", "Ortega", "1990-03-15"),
    ("Dana", "Whitfield", "1980-06-21"),
)
HERO_IDS = tuple(f"synth-hero-0{n}" for n in range(1, 7))
LOOKALIKE_IDS = tuple(f"synth-lookalike-{n:03d}" for n in range(1, 21))
ALL_IDS = HERO_IDS + LOOKALIKE_IDS
FAMILY_NAMES = (
    "Abbott Barnes Chandler Dawson Ellis Fischer Gallo Hughes Ibarra Jensen "
    "Kowalski Larsen Mendez Novak Ortiz Patel Rossi Sato Torres Underwood"
).split()

CLAIM_HEADER = (
    "patient_id,claim_id,service_date,diagnosis_codes,procedure_codes,place_of_service,provider"
)
OFFICE = "office,Riverside Rheumatology Group"
PHARMACY = "pharmacy,Corner Pharmacy"
SCORE_HEADER = "patient_id,score,model_name,model_version"
# The scores of the patients that are not given a pattern: a high one for Marcus.
FIXED_SCORES = {"synth-hero-01": 0.95, "synth-hero-05": 0.2}
MALFORMED_OBSERVATION = "obs-hero03-007"


def _ref(pid: str) -> Resource:
    return {"reference": f"Patient/{pid}"}


def _patient(pid: str, given: str, family: str, birth: str) -> Resource:
    name = [{"given": [given], "family": family}]
    return {"resourceType": "Patient", "id": pid, "name": name, "birthDate": birth}


def _condition(pid: str, rid: str, text: str, code: str, day: str) -> Resource:
    coding = [{"system": "http://hl7.org/fhir/sid/icd-10", "code": code}]
    return {
        "resourceType": "Condition",
        "id": rid,
        "code": {"coding": coding, "text": text},
        "subject": _ref(pid),
        "recordedDate": day,
    }


def _observation(pid: str, rid: str, text: str, day: str, **value: Any) -> Resource:
    return {
        "resourceType": "Observation",
        "id": rid,
        "status": "final",
        "code": {"text": text},
        "subject": _ref(pid),
        "effectiveDateTime": day,
        **value,
    }


def _medication(pid: str, rid: str, day: str) -> Resource:
    return {
        "resourceType": "MedicationRequest",
        "id": rid,
        "status": "active",
        "intent": "order",
        "medicationCodeableConcept": {"text": "Naproxen"},
        "subject": _ref(pid),
        "authoredOn": day,
    }


def _encounter(pid: str, rid: str, day: str) -> Resource:
    return {
        "resourceType": "Encounter",
        "id": rid,
        "status": "finished",
        "class": {"code": "AMB"},
        "subject": _ref(pid),
        "period": {"start": f"{day}T09:00:00Z"},
    }


def _bundle(resources: list[Resource]) -> Resource:
    return {
        "resourceType": "Bundle",
        "type": "collection",
        "entry": [{"resource": r} for r in resources],
    }


def _history(
    pid: str,
    names: tuple[str, str, str],
    start: date,
    months: int,
    tag: str,
    code: str = "M54.5",
    text: str = "Chronic back pain",
) -> list[Resource]:
    """A patient with back pain, a visit, a CRP, an NSAID and a blood count over `months`."""
    given, family, birth = names
    end = start + timedelta(days=int(months * 30.4))
    mid = start + (end - start) / 2
    crp = {"value": 6.0, "unit": "mg/L"}
    hemoglobin = {"value": 13.2, "unit": "g/dL"}
    return [
        _patient(pid, given, family, birth),
        _condition(pid, f"{tag}-c1", text, code, start.isoformat()),
        _encounter(pid, f"{tag}-e1", mid.isoformat()),
        _observation(pid, f"{tag}-o1", "C-reactive protein", mid.isoformat(), valueQuantity=crp),
        _medication(pid, f"{tag}-m1", end.isoformat()),
        _observation(pid, f"{tag}-o2", "Hemoglobin", end.isoformat(), valueQuantity=hemoglobin),
    ]


def _marcus(pid: str, names: tuple[str, str, str]) -> list[Resource]:
    """Inflammatory back pain, HLA-B27, uveitis and repeat NSAIDs over two years: High."""
    given, family, birth = names
    return [
        _patient(pid, given, family, birth),
        _condition(pid, "hero01-c1", "Inflammatory back pain", "M45.9", "2022-02-10"),
        _condition(pid, "hero01-c2", "Inflammatory back pain", "M45.0", "2022-09-12"),
        _condition(pid, "hero01-c3", "Anterior uveitis", "H20.0", "2023-04-18"),
        _observation(pid, "hero01-o1", "HLA-B27 positive", "2022-06-01", valueString="Positive"),
        _medication(pid, "hero01-m1", "2022-03-01"),
        _medication(pid, "hero01-m2", "2022-08-15"),
        _encounter(pid, "hero01-e1", "2022-02-10"),
        _encounter(pid, "hero01-e2", "2024-01-22"),
    ]


def _luis(pid: str, names: tuple[str, str, str]) -> list[Resource]:
    """Back pain and little else in under a year: too short to score."""
    given, family, birth = names
    return [
        _patient(pid, given, family, birth),
        _condition(pid, "luis-cond-1", "Back pain", "M54.5", "2024-05-02"),
        _observation(pid, "luis-obs-1", "Pain score", "2024-09-10", valueString="5"),
        _condition(pid, "luis-cond-2", "Seasonal allergies", "J30.2", "2025-02-10"),
    ]


def hero_bundle(index: int, malformed: bool = False) -> Resource:
    pid = HERO_IDS[index]
    names = HEROES[index]
    if index == 0:
        resources = _marcus(pid, names)
    elif index == 4:
        resources = _luis(pid, names)
    else:
        start = date(2022, 1, 10) + timedelta(days=45 * index)
        resources = _history(pid, names, start, 20, f"hero0{index + 1}")
    if index == 2:
        normal = {"value": 2.0, "unit": "mg/L"}
        found = _observation(
            pid, MALFORMED_OBSERVATION, "Normal CRP", "2024-02-01", valueQuantity=normal
        )
        if malformed:
            # No status and no code: the resource fails FHIR R4 structural validation.
            found = {
                "resourceType": "Observation",
                "id": MALFORMED_OBSERVATION,
                "subject": _ref(pid),
                "effectiveDateTime": "2024-02-01",
            }
        resources.append(found)
    return _bundle(resources)


def lookalike_bundle(n: int) -> Resource:
    """Back pain that looks inflammatory but is mechanical or a disc disorder."""
    code, text = ("M54.4", "Mechanical back pain") if n % 2 else ("M51.2", "Lumbar disc disorder")
    months = 8 if n % 7 == 0 else 14 + (n % 5) * 3
    names = ("Pat", FAMILY_NAMES[n - 1], f"{1975 + n}-0{1 + n % 9}-1{n % 10}")
    start = date(2022, 3, 1) + timedelta(days=20 * n)
    resources = _history(LOOKALIKE_IDS[n - 1], names, start, months, f"la{n:03d}", code, text)
    return _bundle(resources)


def _claims_all() -> str:
    lines = [CLAIM_HEADER]
    for k, pid in enumerate(ALL_IDS):
        # Luis's records span under a year; his claims stay inside that span.
        thin = pid == "synth-hero-05"
        first = "2024-06-10" if thin else f"2023-03-1{k % 9 + 1}"
        second = "2024-08-20" if thin else f"2023-05-0{k % 9 + 1}"
        lines.append(f"{pid},CLM-{k + 1:03d}-1,{first},M54.5,99213,{OFFICE}")
        lines.append(f"{pid},CLM-{k + 1:03d}-2,{second},,naproxen 500 mg,{PHARMACY}")
    return "\n".join(lines) + "\n"


def _claims_unmatched() -> str:
    lines = [CLAIM_HEADER]
    for j in range(5):
        lines.append(f"synth-hero-01,CLM-U-{j + 1},2023-0{j + 1}-10,M54.5,99213,{OFFICE}")
    lines.append(f"synth-unknown-99,CLM-U-90,2023-04-05,M54.5,99213,{OFFICE}")
    lines.append(f"synth-unknown-99,CLM-U-91,2023-05-09,,naproxen 500 mg,{PHARMACY}")
    return "\n".join(lines) + "\n"


def _score_of(k: int, pid: str) -> float:
    return FIXED_SCORES.get(pid, round(0.1 + (k * 7 % 8) / 10, 2))


def _model_scores() -> str:
    lines = [SCORE_HEADER]
    for k, pid in enumerate(ALL_IDS):
        lines.append(f"{pid},{_score_of(k, pid)},{MODEL_NAME},{MODEL_VERSION}")
    return "\n".join(lines) + "\n"


def _model_scores_malformed() -> str:
    lines = [SCORE_HEADER]
    for k, pid in enumerate(HERO_IDS):
        value = "not-a-number" if pid == "synth-hero-02" else _score_of(k, pid)
        lines.append(f"{pid},{value},{MODEL_NAME},{MODEL_VERSION}")
    return "\n".join(lines) + "\n"


def _bundle_list(bundles: list[Resource]) -> str:
    return "[\n" + ",\n".join(json.dumps(b, separators=(",", ":")) for b in bundles) + "\n]\n"


def supplied_file(key: str) -> bytes | None:
    """The bytes of the supplied dataset file of this name, or None when there is none."""
    text: str | None
    if key == "hero-bundles.json":
        text = _bundle_list([hero_bundle(i) for i in range(6)])
    elif key == "hero-bundles-malformed.json":
        text = _bundle_list([hero_bundle(i, malformed=True) for i in range(6)])
    elif key == "lookalike-bundles.json":
        text = _bundle_list([lookalike_bundle(n) for n in range(1, 21)])
    elif key == "claims-all.csv":
        text = _claims_all()
    elif key == "claims-unmatched.csv":
        text = _claims_unmatched()
    elif key == "model-scores.csv":
        text = _model_scores()
    elif key == "model-scores-malformed.csv":
        text = _model_scores_malformed()
    elif key == "axspa-pack.yaml":
        text = PACK_FILE.read_text(encoding="utf-8")
    else:
        return None
    return text.encode("utf-8")
