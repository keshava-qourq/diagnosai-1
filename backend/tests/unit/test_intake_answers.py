from app import intake_service as svc
from app.signals.base import Evidence, Item
from app.signals.intake import detect_intake


def _q(qid):
    q = svc.find_question(qid)
    assert q is not None
    return q


def test_ac065_not_sure_is_stored_as_unknown():
    text = svc.answer_text(_q("alternating-buttock-pain"), None, True, [])
    assert text == svc.UNKNOWN_ANSWER


def test_ac062_empty_answer_is_refused():
    assert svc.answer_text(_q("night-pain"), "  ", False, []) is None
    assert svc.answer_text(_q("body-map"), None, False, []) is None


def test_ac062_body_map_joins_areas():
    text = svc.answer_text(_q("body-map"), None, False, ["Lower back", "Left buttock"])
    assert text == "Lower back, Left buttock"


def test_ac066_answer_becomes_signal_and_unknown_does_not():
    def item(qid, ans):
        return Item("intake", qid, None, f"{qid}: {ans}", question_id=qid, answer=ans)

    ev = Evidence(answers=[item("night-pain", "Yes"), item("alternating-buttock-pain", "Not sure")])
    keys = [s.key for s in detect_intake(ev)]
    assert keys == ["intake-night-pain"]
