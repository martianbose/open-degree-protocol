"""Tests for curriculum linting, provenance digests, signatures, and chain audits."""

from academic_engine.auditor import audit_credential_chain
from academic_engine.linter import lint_curriculum
from academic_engine.models import (
    CourseModule,
    CredentialRecord,
    ExternalAssertion,
    sign_credential,
)
from courses.industry_catalog import INDUSTRY_COURSES


def test_industry_catalog_passes_lint():
    assert lint_curriculum(INDUSTRY_COURSES) == []


def test_linter_detects_cycles_missing_prereqs_and_hooks():
    modules = [
        CourseModule("A", "Alpha", "BSC", ["ML"], ["B"], "repo", "hook"),
        CourseModule("B", "Beta", "BSC", ["ML"], ["A"], "repo", "hook"),
        CourseModule("C", "Gamma", "BSC", [], ["MISSING"], "", ""),
    ]
    issues = lint_curriculum(modules)
    assert any("cycle detected" in i for i in issues)
    assert any("unknown prerequisite MISSING" in i for i in issues)
    assert any("missing industry_tracks" in i for i in issues)
    assert any("missing verifiable artifact_deliverable" in i for i in issues)
    assert any("missing student engagement_hook" in i for i in issues)


def test_signed_chained_credentials_pass_audit():
    catalog = {m.code: m for m in INDUSTRY_COURSES}
    secret = b"protocol-test-secret"
    secrets = {"issuer-v1": secret}

    k12 = sign_credential(
        CredentialRecord(
            "cred-k12",
            "Student",
            "K-12",
            ["IND-101"],
            external_assertions=[
                ExternalAssertion("coursera", "Partner", "coursera:python-git", verified=True)
            ],
        ),
        secret=secret,
        key_id="issuer-v1",
    )
    bsc = sign_credential(
        CredentialRecord(
            "cred-bsc",
            "Student",
            "BSC",
            ["IND-204", "IND-310"],
            parent_credential_id="cred-k12",
            parent_digest=k12.payload_digest(),
        ),
        secret=secret,
        key_id="issuer-v1",
    )

    errors = audit_credential_chain(
        [k12, bsc],
        catalog,
        signing_secrets=secrets,
        require_signatures=True,
    )
    assert errors == []


def test_auditor_catches_tampered_parent_digest_and_bad_signature():
    catalog = {m.code: m for m in INDUSTRY_COURSES}
    secret = b"protocol-test-secret"

    k12 = sign_credential(
        CredentialRecord("cred-k12", "Student", "K-12", ["IND-101"]),
        secret=secret,
        key_id="issuer-v1",
    )
    tampered_bsc = sign_credential(
        CredentialRecord(
            "cred-bsc",
            "Student",
            "BSC",
            ["IND-204"],
            parent_credential_id="cred-k12",
            parent_digest="0" * 64,
        ),
        secret=secret,
        key_id="issuer-v1",
    )
    errors = audit_credential_chain(
        [k12, tampered_bsc],
        catalog,
        signing_secrets={"issuer-v1": secret},
        require_signatures=True,
    )
    assert any("parent_digest mismatch" in e for e in errors)

    unverified_mooc = CredentialRecord(
        "cred-mooc",
        "Student",
        "K-12",
        ["IND-101"],
        external_assertions=[ExternalAssertion("edx", "edX", "edx:1", verified=False)],
    )
    mooc_errors = audit_credential_chain([unverified_mooc], catalog)
    assert any("unverified external assertion" in e for e in mooc_errors)
