"""Tests for Coursera, edX, app lecture, and university credit eligibility."""

from courses.channels.mooc_and_university_bridge import DELIVERY_MAPPINGS
from integrations.delivery_bridge import resolve_credit_eligibility


def test_coursera_requires_capstone_gate():
    pending = resolve_credit_eligibility(
        DELIVERY_MAPPINGS, {"coursera:python-git-automation"}, capstone_passed=False
    )
    assert pending["eligible"] is False

    passed = resolve_credit_eligibility(
        DELIVERY_MAPPINGS, {"coursera:python-git-automation"}, capstone_passed=True
    )
    assert passed["eligible"] is True
    assert passed["matched_channels"] == ["coursera"]


def test_university_direct_credit_passes():
    result = resolve_credit_eligibility(
        DELIVERY_MAPPINGS, {"univ:CS310-APPLIED-ML"}, capstone_passed=False
    )
    assert result["eligible"] is True
    assert result["matched_channels"] == ["university"]
