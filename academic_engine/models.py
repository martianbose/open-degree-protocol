"""Core models for credentials, courses, provenance digests, and signing."""

from dataclasses import dataclass, field
import hashlib
import hmac
import json


def _canonical_payload(data: dict) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")


@dataclass(frozen=True)
class CourseModule:
    code: str
    title: str
    tier: str  # K-12, BSC, MSC, PHD
    industry_tracks: list[str] = field(default_factory=list)
    prerequisites: list[str] = field(default_factory=list)
    artifact_deliverable: str = ""
    engagement_hook: str = ""


@dataclass(frozen=True)
class ExternalAssertion:
    channel: str  # coursera | edx | app_lecture | university
    provider: str
    external_ref: str
    verified: bool = True

    def digest(self) -> str:
        payload = {
            "channel": self.channel,
            "provider": self.provider,
            "external_ref": self.external_ref,
            "verified": self.verified,
        }
        return hashlib.sha256(_canonical_payload(payload)).hexdigest()


@dataclass(frozen=True)
class CredentialRecord:
    credential_id: str
    holder: str
    tier: str
    completed_codes: list[str]
    parent_credential_id: str | None = None
    parent_digest: str | None = None
    external_assertions: list[ExternalAssertion] = field(default_factory=list)
    issuer_key_id: str | None = None
    signature: str | None = None

    def payload_digest(self) -> str:
        assertion_digests = sorted(a.digest() for a in self.external_assertions)
        payload = {
            "credential_id": self.credential_id,
            "holder": self.holder,
            "tier": self.tier,
            "completed_codes": sorted(self.completed_codes),
            "parent_credential_id": self.parent_credential_id,
            "parent_digest": self.parent_digest,
            "assertion_digests": assertion_digests,
            "issuer_key_id": self.issuer_key_id,
        }
        return hashlib.sha256(_canonical_payload(payload)).hexdigest()


def sign_credential(record: CredentialRecord, secret: bytes, key_id: str = "default-key") -> CredentialRecord:
    signed_base = CredentialRecord(
        credential_id=record.credential_id,
        holder=record.holder,
        tier=record.tier,
        completed_codes=list(record.completed_codes),
        parent_credential_id=record.parent_credential_id,
        parent_digest=record.parent_digest,
        external_assertions=list(record.external_assertions),
        issuer_key_id=key_id,
        signature=None,
    )
    digest = signed_base.payload_digest().encode("utf-8")
    mac = hmac.new(secret, digest, hashlib.sha256).hexdigest()
    return CredentialRecord(
        credential_id=signed_base.credential_id,
        holder=signed_base.holder,
        tier=signed_base.tier,
        completed_codes=signed_base.completed_codes,
        parent_credential_id=signed_base.parent_credential_id,
        parent_digest=signed_base.parent_digest,
        external_assertions=signed_base.external_assertions,
        issuer_key_id=signed_base.issuer_key_id,
        signature=mac,
    )


def verify_credential_signature(record: CredentialRecord, secret: bytes) -> bool:
    if not record.signature or not record.issuer_key_id:
        return False
    expected = sign_credential(record, secret=secret, key_id=record.issuer_key_id).signature
    if not expected:
        return False
    return hmac.compare_digest(record.signature, expected)
