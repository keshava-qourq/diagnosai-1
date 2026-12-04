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
