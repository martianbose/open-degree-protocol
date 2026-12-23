"""Tests for objective blind grading aggregation and moderation thresholds."""

import pytest

from academic_engine.grading import aggregate_blind_scores


def test_trimmed_mean_and_moderation_flag():
    result = aggregate_blind_scores([88.0, 91.0, 42.0, 90.0], flag_spread_threshold=25.0)
    assert result["raw_count"] == 4
    assert result["trimmed_mean"] == 89.0
    assert result["spread"] == 49.0
    assert result["needs_moderation"] is True


def test_tight_scores_do_not_flag_moderation():
    result = aggregate_blind_scores([84.0, 86.0, 85.0], flag_spread_threshold=25.0)
    assert result["trimmed_mean"] == 85.0
    assert result["needs_moderation"] is False


def test_empty_scores_raise():
    with pytest.raises(ValueError):
        aggregate_blind_scores([])
