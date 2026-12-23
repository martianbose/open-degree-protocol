"""Evaluation suite combining curriculum linting, grading moderation, and chain audits."""

from academic_engine.auditor import audit_credential_chain
from academic_engine.grading import aggregate_blind_scores
from academic_engine.linter import lint_curriculum
from academic_engine.models import CredentialRecord
from courses.industry_catalog import INDUSTRY_COURSES


def run_all_evaluations() -> dict:
    lint_issues = lint_curriculum(INDUSTRY_COURSES)
    catalog = {m.code: m for m in INDUSTRY_COURSES}

    k12 = CredentialRecord("cred-k12", "Learner", "K-12", ["IND-101"])
    bsc = CredentialRecord(
        "cred-bsc",
        "Learner",
        "BSC",
        ["IND-204", "IND-310"],
        parent_credential_id=k12.credential_id,
        parent_digest=k12.payload_digest(),
    )
    msc = CredentialRecord(
        "cred-msc",
        "Learner",
        "MSC",
        ["IND-420"],
        parent_credential_id=bsc.credential_id,
        parent_digest=bsc.payload_digest(),
    )
    phd = CredentialRecord(
        "cred-phd",
        "Learner",
        "PHD",
        ["IND-530"],
        parent_credential_id=msc.credential_id,
        parent_digest=msc.payload_digest(),
    )
    chain = [k12, bsc, msc, phd]
    audit_errors = audit_credential_chain(chain, catalog)
    grading_summary = aggregate_blind_scores([88.0, 91.0, 42.0, 90.0])

    return {
        "lint_issues": lint_issues,
        "audit_errors": audit_errors,
        "grading_summary": grading_summary,
    }


if __name__ == "__main__":
    print(run_all_evaluations())
