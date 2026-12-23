"""Industry-valued training courses mapped to competency artifacts."""

from academic_engine.models import CourseModule

INDUSTRY_COURSES: list[CourseModule] = [
    CourseModule(
        code="IND-101",
        title="Applied Python, Git & Reproducible Workflows",
        tier="K-12",
        industry_tracks=["Software Engineering", "Data Science"],
        prerequisites=[],
        artifact_deliverable="CLI tool with automated pytest suite and CI workflow",
        engagement_hook="Debug real broken commits instead of copying textbook snippets",
    ),
    CourseModule(
        code="IND-204",
        title="Data Modeling, SQL & Warehousing",
        tier="BSC",
        industry_tracks=["Data Engineering", "Analytics"],
        prerequisites=["IND-101"],
        artifact_deliverable="Partitioned schema, migration scripts, and query latency report",
        engagement_hook="Fix a slow checkout query that spikes p99 latency during flash sales",
    ),
    CourseModule(
        code="IND-310",
        title="Applied Machine Learning & Evaluation",
        tier="BSC",
        industry_tracks=["AI/ML", "Applied Research"],
        prerequisites=["IND-204"],
        artifact_deliverable="Leakage-audited baseline, error-slice report, and model card",
        engagement_hook="Catch data leakage before it inflates offline validation scores",
    ),
    CourseModule(
        code="IND-420",
        title="MLOps, LLM Systems & Reliability Engineering",
        tier="MSC",
        industry_tracks=["MLOps", "AI Platform"],
        prerequisites=["IND-310"],
        artifact_deliverable="Versioned inference pipeline with drift alerts and rollback drill",
        engagement_hook="Simulate a silent prompt/model regression and recover in under 5 minutes",
    ),
    CourseModule(
        code="IND-530",
        title="Autonomous Agents, Governance & Verification",
        tier="PHD",
        industry_tracks=["AI Safety", "Enterprise Automation"],
        prerequisites=["IND-420"],
        artifact_deliverable="Deterministic fallback harness with audit trail and eval benchmark",
        engagement_hook="Stress-test multi-step tool loops against adversarial edge cases",
    ),
]
