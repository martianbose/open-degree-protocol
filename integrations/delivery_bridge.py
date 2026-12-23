"""Map Coursera, edX, app lectures, and university courses onto protocol modules."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class DeliveryMapping:
    protocol_code: str
    channel: str  # "app_lecture" | "coursera" | "edx" | "university"
    provider: str
    external_ref: str
    requires_capstone_verification: bool = True
    credit_weight: float = 1.0
    notes: list[str] = field(default_factory=list)


def resolve_credit_eligibility(
    mappings: list[DeliveryMapping],
    completed_refs: set[str],
    capstone_passed: bool,
) -> dict:
    matched = [m for m in mappings if m.external_ref in completed_refs]
    if not matched:
        return {"eligible": False, "reason": "no matching external or lecture completion"}
    needs_gate = any(m.requires_capstone_verification for m in matched)
    if needs_gate and not capstone_passed:
        return {
            "eligible": False,
            "reason": "external/MOOC completion recorded; artifact or proctored gate still required",
            "matched_channels": sorted({m.channel for m in matched}),
        }
    return {
        "eligible": True,
        "matched_channels": sorted({m.channel for m in matched}),
        "effective_weight": max(m.credit_weight for m in matched),
    }
