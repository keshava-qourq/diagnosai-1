from datetime import date

from app.condition_pack import registry
from app.demo_dataset import ensure_demo_patient
from app.services import find_patient, score_patient

AS_OF = date(2025, 6, 30)


def _score(db, ref):
    ensure_demo_patient(db, ref)
    pack, _ = registry.reload_pack(db)
    return score_patient(db, find_patient(db, ref), pack, AS_OF)


def test_ac050_hannah_is_pulled_down_and_names_the_alternative(db_session):
    result = _score(db_session, "synth-hero-03")
    assert result["tier"] in ("low", "medium", "moderate")
    assert {c["id"] for c in result["counterEvidence"]} >= {
        "postpartum_onset",
        "iliac_side_only_sclerosis",
        "no_erosions",
        "normal_crp",
        "pain_worse_standing",
    }
    assert any("osteitis condensans ilii" in a for a in result["namedAlternatives"])
    assert result["signals"]


def test_ac051_dana_is_never_high(db_session):
    result = _score(db_session, "synth-hero-06")
    assert result["tier"] != "high"
    ids = {c["id"] for c in result["counterEvidence"]}
    assert {"normal_labs", "poor_nsaid_response", "widespread_pain"} <= ids


def test_ac052_fired_rule_states_evidence_and_adjustment(db_session):
    result = _score(db_session, "synth-hero-06")
    for rule in result["counterEvidence"]:
        assert rule["evidence"]
        assert rule["tierAdjustment"]
        assert rule["name"]


def test_ac050_scoring_twice_gives_the_same_result(db_session):
    first = _score(db_session, "synth-hero-03")
    second = _score(db_session, "synth-hero-03")
    assert first["tier"] == second["tier"]
    assert first["counterEvidence"] == second["counterEvidence"]
