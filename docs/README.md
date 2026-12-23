# LoopPilot Documentation Index

This is the source repository documentation index. Shipped Skill installations
include only the 77 pure-runtime files listed in
[`distribution/managed-files.txt`](../distribution/managed-files.txt).

## Core Guides

- [Protocol constitution and canonical ownership map](protocol-constitution.md)
  — logical architecture layers, non-negotiable invariants, and single-authority
  ownership table for every core protocol concept.
- [Installation and distribution guide](installation.md) — managed files,
  install, status, update, backup, and uninstall behavior.
- [Validation guide](validation.md) — fast static, unit-test, Mermaid, and
  cross-platform installation checks.
- [Validate CI](https://github.com/tutict/LoopPilot/actions/workflows/validate.yml?query=branch%3Amain)
  — automated checks across Linux (Ubuntu), macOS, and Windows (PowerShell 5.1 + Git Bash).
- [Host capabilities](host-capabilities.md) — capability levels, observed host
  capability contract, and degradation boundaries.
- [Safety and stopping](safety-and-stopping.md) — authorization and stop rules.

## Protocol Support

- [Skill collaboration](skill-collaboration.md) — combine domain Skills with
  one Plan while preserving verification, scope, and action-specific authority.
- [Diagnosis, verification, and review methods](diagnosis-and-verification-methods.md)
  — root-cause diagnosis, conditional red-green testing, reuse-first design,
  and impact-scope review.
- [Architecture evolution, anti-decay, and ADRs](architecture-evolution-and-anti-decay.md)
  — global-optimum decision gate, five decay signals, cumulative iteration
  audit, and human-readable project ADRs.
- [Mode selection and escalation](mode-selection-and-escalation.md) — Product
  Risk, review depth, Coordination Necessity, and mode selection.
- [Coordination necessity and delegation fallback](coordination-necessity-and-delegation-fallback.md)
  — delegation criteria, deterministic cases, and fallback rules.
- [Multi-Agent coordination](multi-agent-coordination.md) — Supervisor, Worker,
  Reviewer, and Integrator responsibilities.
- [Protocol modes and state sources](protocol-modes-and-state-sources.md) —
  mode boundaries and lifecycle authority.
- [Lifecycle authority and derived projections](lifecycle-authority-and-derived-projections.md)
  — single-authority rules and Closure consistency extraction.
- [Loop Engineering model](loop-engineering-model.md) — bounded Loop structure.
- [Full Loop quickstart](full-loop-quickstart.md) — minimal template subsets,
  critical-path Task DAG scheduling, early vertical-slice integration, and
  validation pre-flight (with [walkthrough](../examples/full-loop-walkthrough.md)).
- [Full Loop delivery](full-loop-delivery-review-and-closure.md) and
  [recovery](full-loop-checkpoint-and-context-recovery.md) — delivery, review,
  rework, closure, Checkpoint, and resume contracts.
- [Project Closure and final delivery](project-closure-and-final-delivery.md) —
  multi-Loop completion and release-readiness separation.
- [Installation validation](../INSTALLATION-VALIDATION.md) — executable
  installation lifecycle scenarios.

## Historical Archive

- [Archive index](archive/README.md) — historical pre-v1.0 design and
  distribution reports. Pre-release RC1–RC13 records remain preserved in Git
  history.
