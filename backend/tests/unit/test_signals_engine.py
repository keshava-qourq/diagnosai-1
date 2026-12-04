from datetime import date

from app.signals.base import Evidence, Item
from app.signals.engine import run_detectors


def _evidence() -> Evidence:
    return Evidence(
        birth_date=date(1980, 1, 1),
        records=[Item("record", "r1", date(2010, 1, 1), "bp", ("M54.5", "L40.0"))],
        claims=[Item("claim", "c1", date(2011, 1, 1), "bp", ("M54.5",))],
        answers=[Item("intake", "a1", date(2020, 1, 1), "q", question_id="night-pain", answer="Y")],
    )


def test_ac023_signals_counted_once_and_deterministic():
    first = run_detectors(_evidence())
    second = run_detectors(_evidence())
    keys = [s.key for s in first]
    assert len(keys) == len(set(keys))
    assert first == second
    assert "chronic-back-pain-onset-under-45" in keys
    assert "psoriasis" in keys
    assert "intake-night-pain" in keys
