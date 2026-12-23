from __future__ import annotations
from dataclasses import dataclass, field
import hashlib
import json
from statistics import median
from typing import Dict, List, Optional, Tuple

from .models import GradingScheme


@dataclass(frozen=True)
class RubricCriterion:
    criterion_id: str
    description: str
    weight: float
    max_points: float = 4.0
    anchors: Dict[int, str] = field(default_factory=dict)


@dataclass(frozen=True)
class BlindEvaluation:
    submission_id: str
    evaluator_id: str
    scores: Dict[str, float]
    evidence_refs: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class GradingAuditResult:
    submission_id: str
    numeric_score: float
    derived_label: str
    inter_rater_spread: float
    needs_moderation: bool
    moderation_reason: Optional[str]
    rubric_digest: str


DEFAULT_GPA_THRESHOLDS: List[Tuple[float, str]] = [
    (93.0, "A"), (90.0, "A-"), (87.0, "B+"), (83.0, "B"),
    (80.0, "B-"), (77.0, "C+"), (73.0, "C"), (60.0, "D"), (0.0, "F"),
]

DEFAULT_MASTERY_THRESHOLDS: List[Tuple[float, str]] = [
    (90.0, "MASTERED"), (75.0, "PROFICIENT"), (50.0, "DEVELOPING"), (0.0, "EMERGING"),
]


class ObjectiveGradingEngine:
    def __init__(self, max_allowed_spread: float = 15.0):
        self.max_allowed_spread = max_allowed_spread

    @staticmethod
    def rubric_digest(criteria: List[RubricCriterion]) -> str:
        canonical = json.dumps(
            [
                {
                    "id": c.criterion_id,
                    "weight": c.weight,
                    "max_points": c.max_points,
                    "anchors": c.anchors,
                }
                for c in sorted(criteria, key=lambda x: x.criterion_id)
            ],
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    @staticmethod
    def _score_to_label(score_pct: float, scheme: GradingScheme) -> str:
        thresholds = (
            DEFAULT_MASTERY_THRESHOLDS
            if scheme == GradingScheme.MASTERY_QUALITATIVE
            else DEFAULT_GPA_THRESHOLDS
        )
        for cutoff, label in thresholds:
            if score_pct >= cutoff:
                return label
        return thresholds[-1][1]

    def evaluate(
        self,
        submission_id: str,
        criteria: List[RubricCriterion],
        evaluations: List[BlindEvaluation],
        scheme: GradingScheme,
    ) -> GradingAuditResult:
        if not criteria:
            raise ValueError("ERR_EMPTY_RUBRIC: At least one criterion is required.")
        if round(sum(c.weight for c in criteria), 4) != 1.0:
            raise ValueError("ERR_RUBRIC_WEIGHT_SUM: Criterion weights must sum to 1.0.")
        if not evaluations:
            raise ValueError("ERR_NO_EVALUATIONS: At least one blind evaluation is required.")

        by_id = {c.criterion_id: c for c in criteria}
        evaluator_totals: List[float] = []

        for ev in evaluations:
            if ev.submission_id != submission_id:
                raise ValueError(f"ERR_SUBMISSION_MISMATCH: Expected {submission_id}, got {ev.submission_id}.")
            total_pct = 0.0
            for cid, crit in by_id.items():
                if cid not in ev.scores:
                    raise ValueError(f"ERR_MISSING_CRITERION_SCORE: Missing {cid} from {ev.evaluator_id}.")
                raw = ev.scores[cid]
                if not (0.0 <= raw <= crit.max_points):
                    raise ValueError(
                        f"ERR_SCORE_OUT_OF_BOUNDS: {cid} score {raw} outside [0, {crit.max_points}]."
                    )
                total_pct += (raw / crit.max_points) * crit.weight * 100.0
            evaluator_totals.append(round(total_pct, 2))

        spread = round(max(evaluator_totals) - min(evaluator_totals), 2)
        needs_mod = spread > self.max_allowed_spread
        reason = (
            f"ERR_HIGH_RATER_DISAGREEMENT: Spread {spread} pts exceeds {self.max_allowed_spread} pts."
            if needs_mod
            else None
        )

        if len(evaluator_totals) >= 3:
            ordered = sorted(evaluator_totals)
            trimmed = ordered[1:-1]
            final_pct = round(sum(trimmed) / len(trimmed), 2)
        else:
            final_pct = round(float(median(evaluator_totals)), 2)

        return GradingAuditResult(
            submission_id=submission_id,
            numeric_score=final_pct,
            derived_label=self._score_to_label(final_pct, scheme),
            inter_rater_spread=spread,
            needs_moderation=needs_mod,
            moderation_reason=reason,
            rubric_digest=self.rubric_digest(criteria),
        )
