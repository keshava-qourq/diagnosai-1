from datetime import date

from app.signals.base import Evidence, Item
from app.signals.diagnosis import detect_back_pain, detect_diagnosis_signals


def test_ac023_back_pain_before_45_across_providers():
    ev = Evidence(
        birth_date=date(1980, 1, 1),
        records=[Item("record", "r1", date(2010, 3, 1), "bp", ("M54.5",), "Dr A")],
        claims=[
            Item("claim", "c1", date(2008, 2, 1), "bp", ("M54.9",), "Dr B"),
            Item("claim", "c2", date(2030, 2, 1), "late", ("M54.9",), "Dr B"),
        ],
    )
    (sig,) = detect_back_pain(ev)
    assert sig.date == "2008-02-01"
    assert len(sig.items) == 2


def test_ac023_no_signal_after_45():
    ev = Evidence(
        birth_date=date(1950, 1, 1),
        records=[Item("record", "r1", date(2010, 3, 1), "bp", ("M54.5",))],
    )
    assert detect_back_pain(ev) == []


def test_ac024_each_signal_detected_separately_with_link():
    ev = Evidence(
        records=[Item("record", "r1", date(2020, 1, 1), "u", ("H20.01",))],
        claims=[Item("claim", "c1", date(2020, 1, 2), "p", ("L40.0", "K51.9"))],
    )
    sigs = {s.key: s for s in detect_diagnosis_signals(ev)}
    assert set(sigs) == {"uveitis", "psoriasis", "ibd"}
    assert sigs["uveitis"].source_links[0].source_ref_id == "r1"
    assert sigs["psoriasis"].source_links[0].source_type == "claim"
