from datetime import date

from app.signals.base import Evidence, Item
from app.signals.care_seeking import detect_care_seeking
from app.signals.intake import detect_intake


def test_ac027_care_seeking_counts_visits_types_and_period():
    ev = Evidence(
        records=[
            Item("record", "e1", date(2019, 1, 1), "Primary care visit", kind="Encounter"),
            Item("record", "e2", date(2020, 1, 1), "Physiotherapy visit", kind="Encounter"),
            Item("record", "e3", date(2021, 1, 1), "Emergency visit", kind="Encounter"),
        ]
    )
    (sig,) = detect_care_seeking(ev)
    assert sig.visit_count == 3
    assert sig.provider_type_count == 3
    assert (sig.period_start, sig.period_end) == ("2019-01-01", "2021-01-01")


def test_ac027_single_visit_is_not_a_pattern():
    ev = Evidence(
        records=[Item("record", "e1", date(2019, 1, 1), "Primary care", kind="Encounter")]
    )
    assert detect_care_seeking(ev) == []


def test_ac028_each_answer_is_you_told_us():
    ev = Evidence(
        answers=[
            Item("intake", "a1", date(2020, 1, 1), "q", question_id="night-pain", answer="Yes"),
            Item("intake", "a2", date(2020, 1, 1), "q", question_id="family-history", answer="No"),
            Item("intake", "a3", date(2020, 1, 1), "q", question_id="other", answer="x"),
        ]
    )
    sigs = detect_intake(ev)
    assert len(sigs) == 2
    assert {s.tag for s in sigs} == {"You told us"}
