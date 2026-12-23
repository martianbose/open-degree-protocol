"""Adapters normalizing xAPI statements and Open Badges 3.0 assertions."""

from typing import Any

from academic_engine.models import ExternalAssertion


def parse_xapi_completion(statement: dict[str, Any], channel: str = "app_lecture") -> ExternalAssertion:
    result = statement.get("result") or {}
    completion = bool(result.get("completion", False))
    success = result.get("success", True)
    verified = completion and bool(success)

    actor = statement.get("actor") or {}
    provider = str(actor.get("name") or actor.get("mbox") or "xapi-lrs")

    obj = statement.get("object") or {}
    ext_ref = str(obj.get("id") or statement.get("id") or "")
    if not ext_ref:
        raise ValueError("xAPI statement missing object.id or id")

    return ExternalAssertion(
        channel=channel,
        provider=provider,
        external_ref=ext_ref,
        verified=verified,
    )


def parse_open_badge_v3(credential: dict[str, Any], channel: str = "coursera") -> ExternalAssertion:
    issuer = credential.get("issuer")
    if isinstance(issuer, dict):
        provider = str(issuer.get("name") or issuer.get("id") or "open-badge-issuer")
    else:
        provider = str(issuer or "open-badge-issuer")

    ext_ref = str(credential.get("id") or "")
    if not ext_ref:
        raise ValueError("Open Badges 3.0 credential missing id")

    credential_subject = credential.get("credentialSubject") or {}
    revoked = bool(credential.get("revoked", False) or credential_subject.get("revoked", False))
    has_achievement = bool(credential_subject.get("achievement") or credential.get("type"))
    verified = has_achievement and not revoked

    return ExternalAssertion(
        channel=channel,
        provider=provider,
        external_ref=ext_ref,
        verified=verified,
    )
