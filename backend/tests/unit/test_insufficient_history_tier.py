from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import pack_path
from app.services import INSUFFICIENT_TIER, LOW_TIER_NOTICE


def test_ac040_pack_carries_a_sufficiency_threshold():
    pack = parse_pack(pack_path().read_text(encoding="utf-8"))
    assert pack.sufficiency_months > 0


def test_ac040_tier_label_is_distinct_from_low():
    assert INSUFFICIENT_TIER not in {"low", "medium", "moderate", "high"}


def test_ac043_low_notice_states_absence_is_not_negative():
    assert "not a negative finding" in LOW_TIER_NOTICE
