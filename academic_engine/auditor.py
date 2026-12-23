"""Credential chain auditor with provenance digest, signature, and assertion checks."""

from .models import (
    CourseModule,
    CredentialRecord,
    verify_credential_signature,
)

TIER_ORDER = {"K-12": 0, "BSC": 1, "MSC": 2, "PHD": 3}


def audit_credential_chain(
    chain: list[CredentialRecord],
    catalog: dict[str, CourseModule],
    signing_secrets: dict[str, bytes] | None = None,
    require_signatures: bool = False,
) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()
    digests_by_id: dict[str, str] = {}
    completed_pool: set[str] = set()
    prev_rank = -1

    for rec in chain:
        rank = TIER_ORDER.get(rec.tier, -1)
        if rank < prev_rank:
            errors.append(f"{rec.credential_id}: tier regression to {rec.tier}")

        if rec.parent_credential_id:
            if rec.parent_credential_id not in seen_ids:
                errors.append(f"{rec.credential_id}: missing parent {rec.parent_credential_id}")
            else:
                expected_parent_digest = digests_by_id[rec.parent_credential_id]
                if rec.parent_digest != expected_parent_digest:
                    errors.append(f"{rec.credential_id}: parent_digest mismatch")
        elif rec.parent_digest is not None:
            errors.append(f"{rec.credential_id}: parent_digest set without parent_credential_id")

        for assertion in rec.external_assertions:
            if not assertion.verified:
                errors.append(
                    f"{rec.credential_id}: unverified external assertion {assertion.external_ref}"
                )

        if require_signatures or rec.signature is not None:
            key_id = rec.issuer_key_id or ""
            secret = (signing_secrets or {}).get(key_id)
            if not secret:
                errors.append(f"{rec.credential_id}: missing signing secret for key {key_id!r}")
            elif not verify_credential_signature(rec, secret=secret):
                errors.append(f"{rec.credential_id}: invalid credential signature")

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
        digests_by_id[rec.credential_id] = rec.payload_digest()
        prev_rank = rank

    return errors
