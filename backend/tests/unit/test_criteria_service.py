"""Unit tests for the ASAS and SPARTAN criteria (AC-029, AC-030, AC-031)."""

from datetime import date

from app.condition_pack.loader import parse_pack
from app.condition_pack.registry import DEFAULT_PACK_PATH
from app.criteria_service import evaluate_criteria
from app.signals.base import Evidence, Item


def _pack(replace: tuple[str, str] | None = None):
    text = DEFAULT_PACK_PATH.read_text(encoding="utf-8")
    if replace:
        text = text.replace(*replace)
    return parse_pack(text)


def _pain(day: date, ref: str) -> Item:
    return Item("record", ref, day, "Back pain", ("M54.5",), kind="Condition")


def _lab(day: date, ref: str, code: str, value: str, ref_range: str) -> Item:
    raw = {"valueString": value, "referenceRange": [{"text": ref_range}]}
    return Item("record", ref, day, "lab", (code,), kind="Observation", raw=raw)


def _evidence(birth: date, records: list[Item]) -> Evidence:
    return Evidence(birth_date=birth, as_of=date(2023, 6, 30), records=records)


def test_ac029_entry_met_with_dates_and_items() -> None:
    ev = _evidence(
        date(1985, 6, 14), [_pain(date(2023, 1, 12), "a"), _pain(date(2023, 4, 20), "b")]
    )
    entry = evaluate_criteria(ev, _pack()).asas_entry
    assert entry.status == "met"
    assert entry.dates == ["2023-01-12", "2023-04-20"]
    assert len(entry.items) == 2


def test_ac029_entry_not_met_when_onset_after_45() -> None:
    ev = _evidence(date(1970, 3, 3), [_pain(date(2019, 5, 5), "a")])
    entry = evaluate_criteria(ev, _pack()).asas_entry
    assert entry.status == "not_met"
    assert "49" in (entry.reason or "")


def test_ac029_entry_not_met_when_under_three_months() -> None:
    ev = _evidence(date(1992, 9, 19), [_pain(date(2023, 4, 6), "a")])
    entry = evaluate_criteria(ev, _pack()).asas_entry
    assert entry.status == "not_met"
    assert "less than 3 months" in (entry.reason or "")


def test_ac029_flags_are_individually_met_not_met_or_unknown() -> None:
    ev = _evidence(
        date(1985, 6, 14),
        [
            _pain(date(2023, 1, 12), "a"),
            _lab(date(2023, 2, 3), "h", "53943-0", "Positive", "negative"),
            _lab(date(2023, 2, 3), "c", "1988-5", "2", "<5"),
        ],
    )
    flags = {f.key: f.status for f in evaluate_criteria(ev, _pack()).asas_flags}
    assert flags["hla-b27"] == "met"
    assert flags["raised-crp"] == "not_met"
    assert flags["sacroiliac-imaging"] == "unknown"


def test_ac031_absent_data_is_unknown_never_not_met() -> None:
    ev = _evidence(date(1990, 4, 2), [_pain(date(2023, 1, 9), "a")])
    res = evaluate_criteria(ev, _pack())
    for flag in res.asas_flags:
        assert flag.status == "unknown"
        assert flag.reason == "unknown — data not available"


def test_ac031_negative_hla_is_not_met_while_missing_crp_is_unknown() -> None:
    ev = _evidence(
        date(1988, 7, 21),
        [_pain(date(2023, 2, 17), "a"), _lab(date(2023, 3, 10), "h", "53943-0", "Negative", "")],
    )
    flags = {f.key: f.status for f in evaluate_criteria(ev, _pack()).asas_flags}
    assert flags["hla-b27"] == "not_met"
    assert flags["raised-crp"] == "unknown"


def _spartan_evidence() -> Evidence:
    return _evidence(
        date(1989, 8, 8),
        [
            _pain(date(2023, 2, 14), "a"),
            _lab(date(2023, 3, 20), "h", "53943-0", "Positive", ""),
            _lab(date(2023, 3, 20), "c", "1988-5", "12", "<5"),
            Item("record", "e", date(2022, 9, 9), "Eye clinic visit", kind="Encounter"),
        ],
    )


def test_ac030_points_total_and_threshold_reached() -> None:
    sp = evaluate_criteria(_spartan_evidence(), _pack()).spartan
    assert {i.key: i.points for i in sp.items} == {
        "back_pain": 3,
        "hla_b27": 2,
        "raised_crp": 1,
        "uveitis": 0,
    }
    assert sp.total == 6 and sp.threshold_reached is True


def test_ac030_threshold_follows_the_pack() -> None:
    pack = _pack(("threshold: 6", "threshold: 7"))
    sp = evaluate_criteria(_spartan_evidence(), pack).spartan
    assert sp.total == 6 and sp.threshold_reached is False
    assert "not reached" in sp.statement


def test_ac030_no_threshold_result_over_45() -> None:
    ev = _evidence(date(1970, 1, 1), [_pain(date(2000, 1, 1), "a")])
    sp = evaluate_criteria(ev, _pack()).spartan
    assert sp.threshold_reached is None and sp.total == 0


def test_ac094_unknown_items_name_what_would_resolve_them() -> None:
    ev = _evidence(date(1985, 6, 14), [_pain(date(2023, 1, 12), "a")])
    result = evaluate_criteria(ev, _pack())
    flags = {f.key: f for f in result.asas_flags}
    assert flags["hla-b27"].resolution == "HLA-B27 never ordered"
    assert flags["morning-stiffness"].status == "unknown"
    assert "not asked" in (flags["morning-stiffness"].resolution or "")
    hla = next(i for i in result.spartan.items if i.key == "hla_b27")
    assert hla.resolution == "HLA-B27 never ordered"


def test_ac094_answer_resolves_morning_stiffness() -> None:
    ev = _evidence(date(1985, 6, 14), [_pain(date(2023, 1, 12), "a")])
    ev.answers.append(
        Item(
            "intake",
            "q",
            date(2023, 2, 1),
            "x",
            question_id="morning-stiffness",
            answer="60 minutes",
        )
    )
    flag = next(
        f for f in evaluate_criteria(ev, _pack()).asas_flags if f.key == "morning-stiffness"
    )
    assert flag.status == "met"
    assert flag.items[0].source_type == "intake"


def test_ac095_spartan_items_sum_to_total_with_threshold() -> None:
    ev = _evidence(date(1985, 6, 14), [_pain(date(2023, 1, 12), "a")])
    result = evaluate_criteria(ev, _pack()).spartan
    assert sum(i.points for i in result.items) == result.total
    assert result.threshold == _pack().spartan_threshold
