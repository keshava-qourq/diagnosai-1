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
