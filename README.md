# Open Degree Protocol

**Open Degree Protocol** is an open, verifiable academic and credentialing engine spanning **K-12 to Ph.D.** tiers. It connects competency-based, industry-valued training with flexible learning channels—including self-paced app lectures, Coursera, edX, and university-taught courses—under a single audit standard.

## Why It Exists

Traditional transcripts often separate classroom credentials from practical proof of work, while self-paced courses rarely transfer cleanly into degree programs. This repository defines a shared contract where learners earn credit through verifiable artifacts, prerequisite graphs, moderated grading, and tamper-evident credential chains.

## What Is Inside

- **Core Academic Engine (`academic_engine/`)**: Typed models for courses and credentials, a curriculum linter (cycle, prerequisite, and hook checks), an objective blind-grading aggregator with outlier trimming and moderation flags, and a chain auditor enforcing SHA-256 digests and HMAC-SHA256 signatures.
- **Industry Course Catalog (`courses/industry_catalog.py`)**: Progressive tracks (`IND-101` through `IND-530`) aligned with software engineering, data engineering, AI/ML, MLOps, and AI safety, each paired with a concrete deliverable and learner hook.
- **Multi-Channel Delivery Bridge (`integrations/`, `courses/channels/`)**: Equivalence rules that map app lectures, Coursera, edX, and university courses onto protocol modules—supporting direct institutional credit or capstone verification gates.
- **Evaluation Harness (`evaluations/runner.py`)**: End-to-end runner combining curriculum linting, credential-chain auditing, and rubric moderation checks.
- **Test Suite (`tests/`)**: Unit tests covering DAG cycles, missing prerequisites, tier regressions, digest/signature tampering, trimmed grading, and delivery eligibility.
- **Packaging & License (`pyproject.toml`, `LICENSE`)**: Editable Python packaging (`pip install -e .`) and MIT licensing.

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --no-build-isolation -e ".[dev]"
pytest -v
python3 evaluations/runner.py
```
