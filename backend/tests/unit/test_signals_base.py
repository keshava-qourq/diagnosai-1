from datetime import date

from app.signals.base import Item, make_signal, matching_code


def test_ac023_signal_carries_earliest_date_and_items():
    a = Item("record", "r1", date(2020, 5, 1), "x")
    b = Item("claim", "c1", date(2019, 1, 1), "y")
    sig = make_signal("k", "K", "history", [a, b], code_by_ref={"r1": "M54.5"})
    assert sig.date == "2019-01-01"
    assert [i.source_ref_id for i in sig.items] == ["c1", "r1"]
    assert sig.tag == "Insurance claim"
    assert len(sig.source_links) == 2


def test_ac024_code_prefix_ignores_dots():
    item = Item("record", "r1", None, "x", codes=("H20.01",))
    assert matching_code(item, ("H20.0",)) == "H20.01"
    assert matching_code(item, ("L40",)) is None
