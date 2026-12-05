from app import intake_service as svc


def test_ac062_question_set_covers_every_topic():
    ids = [q.question_id for q in svc.INTAKE_SET]
    assert ids == [
        "morning-stiffness",
        "night-pain",
        "improvement-with-exercise",
        "alternating-buttock-pain",
        "nsaid-response",
        "family-history",
        "body-map",
    ]


def test_ac061_every_question_has_a_why_we_ask_note():
    assert all(q.why_we_ask for q in svc.INTAKE_SET)


def test_ac061_progress_shows_position_and_remaining():
    p = svc.build_progress({"morning-stiffness", "night-pain"})
    assert (p.position, p.answered, p.remaining, p.total) == (3, 2, 5, 7)


def test_ac064_next_is_first_unanswered():
    q = svc.next_unanswered({"morning-stiffness", "night-pain", "improvement-with-exercise"})
    assert q is not None and q.question_id == "alternating-buttock-pain"


def test_ac062_complete_when_all_answered():
    assert svc.next_unanswered({q.question_id for q in svc.INTAKE_SET}) is None
