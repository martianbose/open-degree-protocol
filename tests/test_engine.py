"""Smoke tests for Open Degree Protocol."""

from pathlib import Path


def test_repo_layout():
    root = Path(__file__).resolve().parent.parent
    assert (root / "academic_engine" / "__init__.py").exists()
    assert (root / "demo_end_to_end.py").exists()
