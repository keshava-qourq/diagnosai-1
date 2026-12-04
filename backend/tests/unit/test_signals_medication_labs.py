from datetime import date

from app.signals.base import Evidence, Item
from app.signals.labs import detect_labs
from app.signals.medication import detect_nsaid_response


def test_ac025_nsaid_response_cites_fills_and_rating():
    ev = Evidence(
        records=[
            Item("record", "m1", date(2020, 1, 1), "Naproxen 500mg", kind="MedicationRequest"),
            Item("record", "m2", date(2020, 2, 1), "Naproxen 500mg", kind="MedicationRequest"),
        ],
        answers=[
            Item("intake", "a1", date(2020, 3, 1), "x", question_id="nsaid-response", answer="Good")
        ],
    )
    (sig,) = detect_nsaid_response(ev)
    assert {i.source_ref_id for i in sig.items} == {"m1", "m2", "a1"}
    assert sig.answer == "Good"


def test_ac025_no_signal_without_rating():
    ev = Evidence(
        records=[
            Item("record", "m1", date(2020, 1, 1), "Naproxen", kind="MedicationRequest"),
            Item("record", "m2", date(2020, 2, 1), "Naproxen", kind="MedicationRequest"),
        ]
    )
    assert detect_nsaid_response(ev) == []


def test_ac026_lab_has_value_units_range_date():
    raw = {
        "valueQuantity": {"value": 12.5, "unit": "mg/L"},
        "referenceRange": [{"low": {"value": 0}, "high": {"value": 5}}],
    }
    ev = Evidence(
        records=[
            Item("record", "o1", date(2020, 1, 1), "CRP", ("1988-5",), kind="Observation", raw=raw)
        ]
    )
    (sig,) = detect_labs(ev)
    assert (sig.value, sig.units, sig.reference_range) == ("12.5", "mg/L", "0-5 mg/L")
    assert sig.result_date == "2020-01-01"
