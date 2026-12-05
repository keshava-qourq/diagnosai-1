"""AC-067, AC-068: the template visit-prep summary."""

from app.schemas import VisitPrepPattern
from app.visit_prep_service import BASE_QUESTIONS, build_history_account


def test_ac067_questions_include_the_two_asks() -> None:
    assert any("inflammatory back pain" in q for q in BASE_QUESTIONS)
    assert any("HLA-B27" in q for q in BASE_QUESTIONS)


def test_ac067_account_mentions_dates_and_answers() -> None:
    p = [VisitPrepPattern(title="Back pain", description="d", dates=["2020-01-01", "2021-02-02"])]
    text = build_history_account(p, {"night-pain": "Yes"})
    assert "2020-01-01" in text and "2021-02-02" in text and "You said: Yes" in text


def test_ac068_account_has_no_score_or_tier() -> None:
    text = build_history_account([], {}).lower()
    assert "score" not in text and "tier" not in text and "likely" not in text
