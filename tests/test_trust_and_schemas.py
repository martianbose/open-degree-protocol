"""Tests for issuer key lifecycle policies and xAPI / Open Badges 3.0 adapters."""

from datetime import datetime, timedelta, timezone

from academic_engine.auditor import IssuerKeyPolicy, audit_credential_chain
from academic_engine.models import CredentialRecord, sign_credential
from courses.industry_catalog import INDUSTRY_COURSES
from integrations.credentials_schema import parse_open_badge_v3, parse_xapi_completion


def test_key_revocation_and_expiry_window():
    catalog = {m.code: m for m in INDUSTRY_COURSES}
    now = datetime(2026, 12, 23, tzinfo=timezone.utc)
    secret = b"rotated-secret"

    rec = sign_credential(
        CredentialRecord("cred-1", "Learner", "K-12", ["IND-101"]),
        secret=secret,
        key_id="issuer-2026",
    )

    revoked_registry = {
        "issuer-2026": IssuerKeyPolicy(secret=secret, revoked=True),
    }
    revoked_errs = audit_credential_chain(
        [rec], catalog, key_registry=revoked_registry, require_signatures=True, verification_time=now
    )
    assert any("revoked signing key" in e for e in revoked_errs)

    expired_registry = {
        "issuer-2026": IssuerKeyPolicy(
            secret=secret,
            not_before=now - timedelta(days=90),
            expires_at=now - timedelta(days=1),
        ),
    }
    expired_errs = audit_credential_chain(
        [rec], catalog, key_registry=expired_registry, require_signatures=True, verification_time=now
    )
    assert any("outside validity window" in e for e in expired_errs)

    active_registry = {
        "issuer-2026": IssuerKeyPolicy(
            secret=secret,
            not_before=now - timedelta(days=30),
            expires_at=now + timedelta(days=30),
        ),
    }
    assert audit_credential_chain(
        [rec], catalog, key_registry=active_registry, require_signatures=True, verification_time=now
    ) == []


def test_xapi_and_open_badges_adapters():
    xapi_assertion = parse_xapi_completion(
        {
            "id": "stmt-1",
            "actor": {"name": "App LRS"},
            "object": {"id": "https://example.org/courses/ind-101"},
            "result": {"completion": True, "success": True},
        },
        channel="app_lecture",
    )
    assert xapi_assertion.verified is True
    assert xapi_assertion.external_ref == "https://example.org/courses/ind-101"

    badge_assertion = parse_open_badge_v3(
        {
            "id": "urn:uuid:badge-1",
            "type": ["VerifiableCredential", "OpenBadgeCredential"],
            "issuer": {"id": "https://coursera.org", "name": "Coursera"},
            "credentialSubject": {"achievement": {"id": "https://coursera.org/ach/1"}},
        },
        channel="coursera",
    )
    assert badge_assertion.verified is True
    assert badge_assertion.provider == "Coursera"
