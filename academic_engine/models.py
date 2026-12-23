"""Core models for credentials, courses, and evaluation rubrics."""

from dataclasses import dataclass, field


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
class CredentialRecord:
    credential_id: str
    holder: str
    tier: str
    completed_codes: list[str]
    parent_credential_id: str | None = None
