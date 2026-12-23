"""Credential chain auditor for K-12 -> B.Sc. -> M.Sc. -> Ph.D. progression."""

from .models import CourseModule, CredentialRecord

TIER_ORDER = {"K-12": 0, "BSC": 1, "MSC": 2, "PHD": 3}


def audit_credential_chain(
    chain: list[CredentialRecord],
    catalog: dict[str, CourseModule],
) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()
    completed_pool: set[str] = set()
    prev_rank = -1

    for rec in chain:
        rank = TIER_ORDER.get(rec.tier, -1)
        if rank < prev_rank:
            errors.append(f"{rec.credential_id}: tier regression to {rec.tier}")
        if rec.parent_credential_id and rec.parent_credential_id not in seen_ids:
            errors.append(f"{rec.credential_id}: missing parent {rec.parent_credential_id}")
        for code in rec.completed_codes:
            mod = catalog.get(code)
            if not mod:
                errors.append(f"{rec.credential_id}: unknown course {code}")
                continue
            for prereq in mod.prerequisites:
                if prereq not in completed_pool:
                    errors.append(f"{rec.credential_id}: {code} missing prereq {prereq}")
        completed_pool.update(rec.completed_codes)
        seen_ids.add(rec.credential_id)
        prev_rank = rank

    return errors
