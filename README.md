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

## Architecture Flowchart

```mermaid
flowchart TD
    subgraph Channels["Learning Channels"]
        APP["Open Degree App & Lectures"]
        MOOC["Coursera / edX Verified"]
        UNIV["University Seminars & Labs"]
    end

    subgraph Bridge["Delivery & Equivalence Bridge"]
        MAP["DeliveryMapping & ExternalAssertion"]
        GATE{"Capstone / Artifact Gate Required?"}
    end

    subgraph Engine["Academic Engine & Verification"]
        LINT["Curriculum Linter (DAG, Prereqs, Hooks)"]
        GRADE["Blind Grading (Outlier Trimming & Spread Flag)"]
        SIGN["SHA-256 Digest & HMAC-SHA256 Signing"]
        AUDIT["Credential Chain Auditor (K-12 -> B.Sc. -> M.Sc. -> Ph.D.)"]
    end

    subgraph Output["Verifiable Output"]
        CHAIN["Tamper-Evident Credential Chain"]
        EVAL["evaluations/runner.py & pytest CI"]
    end

    APP --> MAP
    MOOC --> MAP
    UNIV --> MAP

    MAP --> GATE
    GATE -- "Yes (MOOC / App)" --> GRADE
    GATE -- "No (Direct Univ Credit)" --> SIGN

    GRADE --> LINT
    LINT --> SIGN
    SIGN --> AUDIT
    AUDIT --> CHAIN
    CHAIN --> EVAL
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --no-build-isolation -e ".[dev]"
pytest -v
python3 evaluations/runner.py
```
