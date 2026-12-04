"""Unit tests for the condition pack loader (AC-019, AC-020, AC-022)."""

import pytest

from app.condition_pack.loader import load_pack_file, parse_pack
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.condition_pack.schema import PackError


def _text() -> str:
    return DEFAULT_PACK_PATH.read_text(encoding="utf-8")


def test_ac019_the_shipped_pack_loads_with_name_version_and_checksum() -> None:
    pack = load_pack_file(DEFAULT_PACK_PATH)
    assert pack.name == "axspa"
    assert pack.version
    assert len(pack.checksum) == 64
    assert pack.signals and pack.counter_evidence and pack.look_alikes and pack.workup_text


def test_ac020_unknown_field_is_rejected_with_its_line() -> None:
    text = _text().replace("tiers:\n", "tiers:\n  bogus: 5\n")
    with pytest.raises(PackError) as err:
        parse_pack(text)
    assert err.value.field == "tiers.bogus"
    assert err.value.line == text.splitlines().index("  bogus: 5") + 1
    assert "unknown field" in str(err.value)


def test_ac020_missing_required_field_is_rejected() -> None:
    text = _text().replace("  medium: 30\n", "")
    with pytest.raises(PackError) as err:
        parse_pack(text)
    assert "medium" in str(err.value)
    assert err.value.field == "tiers"


def test_ac020_out_of_range_threshold_is_rejected_with_its_line() -> None:
    text = _text().replace("high: 60", "high: 600")
    with pytest.raises(PackError) as err:
        parse_pack(text)
    assert err.value.field == "tiers.high"
    assert err.value.line == text.splitlines().index("  high: 600") + 1


def test_ac020_unknown_code_set_reference_is_rejected() -> None:
    text = _text().replace("code_set: uveitis", "code_set: nothing")
    with pytest.raises(PackError) as err:
        parse_pack(text)
    assert "signals" in err.value.field


def test_ac020_invalid_yaml_is_rejected() -> None:
    with pytest.raises(PackError):
        parse_pack("name: [unclosed")


def test_ac022_changing_a_code_in_the_pack_changes_the_codes_matched() -> None:
    before = parse_pack(_text())
    after = parse_pack(_text().replace("[H20, H20.0, H20.9]", "[ZZ99]"))
    assert "H20" in before.code_sets["uveitis"]
    assert after.code_sets["uveitis"] == ("ZZ99",)
    assert before.checksum != after.checksum
