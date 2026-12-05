"""Unit tests for the workup outcome logic."""

from app.condition_pack.loader import load_pack_file
from app.condition_pack.registry import pack_path
from app.outcome_service import matching_rule, missing_results, overall_outcome
from app.schemas import OutcomeCreateRequest


def test_ac111_negative_results_lower_high_to_moderate() -> None:
    pack = load_pack_file(pack_path())
    rule = matching_rule(pack, overall_outcome(["negative"] * 3), "High")
    assert rule is not None and rule.to_tier == "Moderate"


def test_ac113_equivocal_has_no_rule() -> None:
    pack = load_pack_file(pack_path())
    assert overall_outcome(["negative", "borderline", "equivocal"]) == "equivocal"
    assert matching_rule(pack, "equivocal", "Moderate") is None


def test_ac113_positive_raises_moderate() -> None:
    pack = load_pack_file(pack_path())
    rule = matching_rule(pack, "positive", "moderate")
    assert rule is not None and rule.to_tier == "High"


def test_ac111_missing_result_is_named() -> None:
    body = OutcomeCreateRequest(hla_b27_result="negative", crp_result="negative")
    assert missing_results(body) == ["SI-joint MRI result"]
