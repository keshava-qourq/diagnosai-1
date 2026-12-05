"""AC-085 to AC-088: the case summary page is built as a consideration."""

from types import SimpleNamespace

from app.case_summary_service import (
    NO_EVIDENCE_AGAINST,
    assemble,
    tier_label,
    top_evidence,
    workup_as_consideration,
)
from app.condition_pack import registry
from app.condition_pack.loader import load_pack_file


def _pack():
    return load_pack_file(registry.pack_path())


def _patient():
    return SimpleNamespace(dataset_patient_id="synth-x", display_name="X")


def _result(n_rules: int, tier: str = "high") -> dict:
    signals = [
        {
            "id": f"r{i}",
            "label": f"Rule {i}",
            "weight": 10 + i,
            "evidence": [
                {
                    "code": "c",
                    "date": f"2022-0{i + 1}-01",
                    "source": f"record:Condition/{i}",
                    "sourceType": "record",
                    "sourceRefId": str(i),
                }
            ],
        }
        for i in range(n_rules)
    ]
    return {
        "tier": tier,
        "asOfDate": "2025-03-01",
        "signals": signals,
        "detectedSignals": [],
        "counterEvidence": [],
        "lookAlikes": [],
        "namedAlternatives": [],
        "whatWeNeed": ["Completed symptom intake"],
        "workup": ["Order HLA-B27 testing if not already done.", "Refer to rheumatology."],
        "criteriaResults": None,
        "modelScore": None,
        "rulesScore": 70,
    }


def test_ac085_caps_top_evidence_at_five_with_date_and_tag() -> None:
    items = top_evidence(_result(7))
    assert len(items) == 5
    assert all(i.date and i.source_tag == "Record" for i in items)


def test_ac085_fewer_items_are_not_padded() -> None:
    assert len(top_evidence(_result(2))) == 2


def test_ac085_top_card_has_tier_as_of_and_pack_version() -> None:
    pack = _pack()
    page = assemble(pack, _patient(), _result(3))
    assert page.tier == "High"
    assert page.as_of_date == "2025-03-01"
    assert page.pack_version == pack.version


def test_ac087_states_when_no_evidence_against_was_found() -> None:
    page = assemble(_pack(), _patient(), _result(1))
    assert page.evidence_against_statement == NO_EVIDENCE_AGAINST


def test_ac087_insufficient_history_lists_what_we_need_not_workup() -> None:
    page = assemble(_pack(), _patient(), _result(0, "Insufficient history"))
    assert page.tier == "Insufficient history"
    assert page.what_we_need == ["Completed symptom intake"]
    assert page.workup == []


def test_ac088_workup_is_worded_as_a_consideration() -> None:
    page = assemble(_pack(), _patient(), _result(2))
    assert page.workup
    assert not any(w.lower().startswith(("order", "refer", "request")) for w in page.workup)
    assert "not a diagnosis" in page.statement
    assert workup_as_consideration("Start something").startswith("For consideration")


def test_ac088_medium_tier_reads_as_moderate() -> None:
    assert tier_label("medium") == "Moderate"


def _card(db_session, ref: str):
    from app.case_summary_service import build_case_summary
    from app.cohort_dataset import ensure_patient
    from app.services import find_patient

    ensure_patient(db_session, ref)
    patient = find_patient(db_session, ref)
    return build_case_summary(db_session, patient, _pack(), None)


def test_ac089_no_counter_evidence_is_stated_explicitly() -> None:
    card = assemble(_pack(), _patient(), _result(2))
    assert card.evidence_against_items == []
    assert card.evidence_against_statement == NO_EVIDENCE_AGAINST


def test_ac090_conflicting_labels_have_dates_and_plain_statements(db_session) -> None:
    card = _card(db_session, "synth-hero-02")
    labels = {i.label: i.date for i in card.conflicting_label_items}
    assert labels == {"Fibromyalgia": "2019-03-14", "Anxiety": "2020-09-02"}
    text = " ".join(card.plain_statements)
    assert "do not rule out axSpA" in text
    assert "fit fibromyalgia poorly" in text
    assert {i.key for i in card.evidence_against_items} >= {"hla_b27_negative", "normal_crp"}


def test_ac091_ac092_hannah_items_each_carry_a_source(db_session) -> None:
    card = _card(db_session, "synth-hero-03")
    items = {i.key: i for i in card.evidence_against_items}
    for key in (
        "postpartum_onset",
        "iliac_side_only_sclerosis",
        "no_erosions",
        "normal_crp",
        "pain_worse_standing",
    ):
        assert items[key].source_type and items[key].source_ref_id, key
        assert items[key].date, key
    assert items["postpartum_onset"].source_type == "intake"


def test_ac098_alternative_is_a_pattern_not_a_diagnosis() -> None:
    from app.case_summary_service import named_alternatives_from
    from app.schemas import LookAlike

    look = LookAlike(
        id="osteitis_condensans_ilii",
        name="Osteitis condensans ilii pattern",
        alternative="pattern consistent with osteitis condensans ilii",
    )
    plain = LookAlike(id="mechanical_back_pain", name="Mechanical", alternative="Mechanical")
    out = named_alternatives_from([look, plain])
    assert [a.id for a in out] == ["osteitis_condensans_ilii"]
    assert "not a diagnosis" in out[0].statement
    assert "no treatment change" in (out[0].suggested_next_step or "")


def _record(rid: str, resource_type: str, resource: dict, day: str):
    from datetime import date

    return SimpleNamespace(
        id=rid,
        resource_type=resource_type,
        resource=resource,
        effective_date=date.fromisoformat(day),
    )


def test_ac099_every_workup_item_has_a_reason() -> None:
    page = assemble(_pack(), _patient(), _result(2), None, [])
    names = [i.name for i in page.workup_items]
    assert "MRI of the sacroiliac joints" in names
    assert "Rheumatology referral" in names
    assert all(i.reason.strip() for i in page.workup_items)


def test_ac099_moderate_lists_inflammatory_markers() -> None:
    page = assemble(_pack(), _patient(), _result(2, "moderate"), None, [])
    assert {"CRP", "ESR"} <= {i.name for i in page.workup_items}
    assert all(i.status == "suggested" for i in page.workup_items)


def test_ac100_performed_test_is_done_with_date_and_result() -> None:
    rec = _record(
        "r1",
        "Observation",
        {"code": {"text": "HLA-B27"}, "valueString": "positive"},
        "2022-03-14",
    )
    page = assemble(_pack(), _patient(), _result(2), None, [rec])
    items = {i.name: i for i in page.workup_items}
    assert items["HLA-B27"].status == "done"
    assert items["HLA-B27"].done_date == "2022-03-14"
    assert items["HLA-B27"].done_result == "positive"
    assert items["MRI of the sacroiliac joints"].status == "suggested"


def test_ac102_insufficient_history_has_no_workup_items() -> None:
    page = assemble(_pack(), _patient(), _result(0, "Insufficient history"), None, [])
    assert page.workup_items == []
    assert page.what_we_need
