"""AC-069, AC-070: the optional wording pass changes wording only and falls back."""

import logging

import pytest

from app import visit_prep_fluency as fl
from app.schemas import VisitPrepPattern, VisitPrepQuestion, VisitPrepSummary


def _summary() -> VisitPrepSummary:
    return VisitPrepSummary(
        label="x",
        history_account="Your records show 2 things from 2020-01-01.",
        patterns=[
            VisitPrepPattern(
                title="Back pain", description="Seen on 2020-01-01.", dates=["2020-01-01"]
            )
        ],
        questions=[VisitPrepQuestion(text="Should I be tested for HLA-B27?")],
    )


def test_ac069_disabled_without_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VISIT_PREP_FLUENCY_ENABLED", "true")
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert not fl.enabled()
    s = _summary()
    assert fl.polish(s) == s


def test_ac069_disabled_flag_with_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VISIT_PREP_FLUENCY_ENABLED", "false")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    assert not fl.enabled()


def test_ac070_only_wording_changes() -> None:
    s = _summary()
    out = fl.polish(s, lambda t: "Reworded: " + t)
    assert out.history_account != s.history_account
    assert out.patterns[0].title == s.patterns[0].title
    assert out.patterns[0].dates == s.patterns[0].dates
    assert out.questions == s.questions


def test_ac070_failure_falls_back_and_logs(caplog: pytest.LogCaptureFixture) -> None:
    def boom(_: str) -> str:
        raise TimeoutError

    s = _summary()
    with caplog.at_level(logging.ERROR):
        assert fl.polish(s, boom) == s
    assert "wording pass failed" in caplog.text


def test_ac070_rejects_changed_facts_or_tier_wording() -> None:
    s = _summary()
    assert fl.polish(s, lambda t: t.replace("2020", "2021")) == s
    assert fl.polish(s, lambda t: t + " High risk.") == s
