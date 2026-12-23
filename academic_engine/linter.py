"""Curriculum linter for prerequisite DAGs and industry alignment."""

from .models import CourseModule


def lint_curriculum(modules: list[CourseModule]) -> list[str]:
    issues: list[str] = []
    by_code = {m.code: m for m in modules}
    visiting: set[str] = set()
    visited: set[str] = set()

    for m in modules:
        if not m.industry_tracks:
            issues.append(f"{m.code}: missing industry_tracks mapping")
        if not m.artifact_deliverable:
            issues.append(f"{m.code}: missing verifiable artifact_deliverable")
        if not m.engagement_hook:
            issues.append(f"{m.code}: missing student engagement_hook")
        for prereq in m.prerequisites:
            if prereq not in by_code:
                issues.append(f"{m.code}: unknown prerequisite {prereq}")

    def dfs(code: str) -> None:
        if code in visited or code not in by_code:
            return
        if code in visiting:
            issues.append(f"cycle detected involving {code}")
            return
        visiting.add(code)
        for prereq in by_code[code].prerequisites:
            dfs(prereq)
        visiting.remove(code)
        visited.add(code)

    for m in modules:
        dfs(m.code)

    return issues
