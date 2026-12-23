"""Objective grading engine with blind rubric aggregation and outlier trimming."""

from statistics import mean


def aggregate_blind_scores(scores: list[float], flag_spread_threshold: float = 25.0) -> dict:
    if not scores:
        raise ValueError("scores must not be empty")
    ordered = sorted(scores)
    trimmed = ordered[1:-1] if len(ordered) >= 4 else ordered
    spread = ordered[-1] - ordered[0]
    return {
        "raw_count": len(scores),
        "trimmed_mean": round(mean(trimmed), 2),
        "spread": round(spread, 2),
        "needs_moderation": spread >= flag_spread_threshold,
    }
