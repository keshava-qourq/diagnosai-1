from datetime import date

from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import pack_path
from app.models import Patient
from app.services import INSUFFICIENT_TIER, score_patient


def test_ac041_empty_record_names_missing_inputs(db_session):
    pack = parse_pack(pack_path().read_text(encoding="utf-8"))
    patient = Patient(id="p-thin", dataset_patient_id="thin-1", display_name="Thin")
    db_session.add(patient)
    db_session.flush()
    result = score_patient(db_session, patient, pack, date(2025, 3, 3))
    assert result["tier"] == INSUFFICIENT_TIER
    assert any("intake" in n for n in result["whatWeNeed"])
    assert any("CRP or HLA-B27" in n for n in result["whatWeNeed"])
    assert result["lowTierNotice"] is None


def test_ac043_low_result_carries_notice(db_session):
    pack = parse_pack(pack_path().read_text(encoding="utf-8"))
    pack = type(pack)(**{**pack.__dict__, "sufficiency_months": 0})
    patient = Patient(id="p-low", dataset_patient_id="low-1", display_name="Low")
    db_session.add(patient)
    db_session.flush()
    result = score_patient(db_session, patient, pack, date(2025, 3, 3))
    assert result["tier"] == "low"
    assert "not a negative finding" in str(result["lowTierNotice"])
    assert result["whatWeNeed"] == []
