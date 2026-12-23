"""Example mappings connecting app lectures, Coursera, edX, and university courses."""

from integrations.delivery_bridge import DeliveryMapping

DELIVERY_MAPPINGS: list[DeliveryMapping] = [
    DeliveryMapping(
        protocol_code="IND-101",
        channel="app_lecture",
        provider="Open Degree Studio",
        external_ref="app:ind-101-git-pytest",
        requires_capstone_verification=True,
        notes=["Interactive commit-bisect labs inside the mobile/desktop app"],
    ),
    DeliveryMapping(
        protocol_code="IND-101",
        channel="coursera",
        provider="Coursera Partner Track",
        external_ref="coursera:python-git-automation",
        requires_capstone_verification=True,
        notes=["Counts toward prereq check after repo artifact passes linter"],
    ),
    DeliveryMapping(
        protocol_code="IND-310",
        channel="edx",
        provider="edX / Open edX Verified",
        external_ref="edx:cs-ml-eval-verified",
        requires_capstone_verification=True,
        notes=["Pairs theory lectures with leakage-audit notebook"],
    ),
    DeliveryMapping(
        protocol_code="IND-310",
        channel="university",
        provider="Partner University CS Dept",
        external_ref="univ:CS310-APPLIED-ML",
        requires_capstone_verification=False,
        credit_weight=1.0,
        notes=["Taught on campus with faculty-moderated rubric"],
    ),
]
