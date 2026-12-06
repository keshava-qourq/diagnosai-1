"""Unit tests for the worklist service."""

import pytest

from app.worklist_service import STATUS_ORDER, parse_status, status_name


def test_ac075_status_order_is_high_moderate_insufficient_low() -> None:
    assert STATUS_ORDER == ("High", "Moderate", "Insufficient history", "Low")


def test_ac075_tier_words_map_to_statuses() -> None:
    assert status_name("high") == "High"
    assert status_name("medium") == "Moderate"
    assert status_name("moderate") == "Moderate"
    assert status_name("Insufficient history") == "Insufficient history"
    assert status_name("low") == "Low"


def test_ac077_status_filter_parsing() -> None:
    assert parse_status(None) is None
    assert parse_status("  ") is None
    assert parse_status("insufficient history") == "Insufficient history"
    with pytest.raises(ValueError):
        parse_status("urgent")


def test_ac080_span_label_uses_years_or_months() -> None:
    from app.worklist_service import span_label

    assert span_label(10) == "10 months"
    assert span_label(1) == "1 month"
    assert span_label(144) == "12 years"


def test_ac081_insufficient_reason_names_span_and_not_low() -> None:
    from app.worklist_service import _reason

    text = _reason({}, "Insufficient history", None, "10 months", "2025-05-12")
    assert "too short to score" in text
    assert "10 months" in text
    assert "low" not in text.lower()


def test_ac079_reason_names_top_signals() -> None:
    from types import SimpleNamespace as S

    from app.worklist_service import _reason

    item = S(date=None)
    signals = [
        S(key="uveitis", name="Uveitis", items=[item]),
        S(key="nsaid-response", name="NSAID response", items=[item, item]),
        S(key="chronic-back-pain-onset-under-45", name="x", items=[item] * 6),
    ]
    text = _reason({"detectedSignals": signals}, "High", None, "12 years", None)
    assert text == (
        "Top signals: 6 back-pain visits before 45, repeat NSAID fills, one uveitis episode."
    )


def test_ac155_worklist_flags_the_domain_assumption_and_labels_synthetic() -> None:
    from app.case_summary_models import DOMAIN_ASSUMPTION
    from app.worklist_service import build_worklist

    out = build_worklist(None, None)  # type: ignore[arg-type]
    assert out.matching_count == 0
    assert "synthetic" in out.label.lower()
    assert out.domain_assumption == DOMAIN_ASSUMPTION
    assert "Energy & Utilities" in DOMAIN_ASSUMPTION
    assert "confirm" in DOMAIN_ASSUMPTION
