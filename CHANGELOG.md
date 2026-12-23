# Changelog

## v1.4.1 -- 2026-12-23

Protocol Architecture Hardening & Conformance Tightening (`77` pure-runtime
managed files unchanged; zero new roles, statuses, Ledgers, Barriers, or
runtime dependencies; `SKILL.md` trimmed from `1,879` to `1,849` words pure
ASCII/LF).

- **Protocol Constitution Structured Validation
  (`docs/protocol-constitution.md`, `scripts/validate.py`, `docs/validation.md`):**
  - Splits the combined `Full Loop Execution, Recovery & Project Closure` row
    in `Canonical Ownership Map` into three single-owner rows (`Full Loop
    Execution, Delivery Review & Loop Closure`, `Full Loop Checkpoint &
    Context Recovery`, and `Project Closure & Final Delivery`) and fixes the
    double-hyphen GitHub heading anchor for
    `docs/full-loop-quickstart.md#2-critical-path-task-dag--capacity-control-brookss-law`.
  - Adds `validate_protocol_constitution` in `scripts/validate.py` to enforce
    unique concepts, exactly one Canonical Definition link per concept, valid
    GitHub-style heading anchors on linked targets, required canonical owner
    coverage, and existing `Maintenance Validation` script/test paths.
- **Entry Routing & `SKILL.md` Word-Budget Headroom (`SKILL.md`, `AGENTS.md`,
  `docs/skill-evolution.md`):**
  - Wires `docs/protocol-constitution.md` into maintainer entry points
    (`AGENTS.md` `## Before Work` and `docs/skill-evolution.md` `## Prepare
    and test a candidate`) without spending runtime prompt budget.
  - Trims redundant wording in `SKILL.md` (`1,879` -> `1,849` words, creating
    `31` words of headroom under the `1,880`-word regression ceiling) and adds
    `docs/host-capabilities.md` to `SKILL.md` §10 for on-demand host
    degradation lookup.
- **Host Capability Tri-State Evidence Semantics (`docs/host-capabilities.md`):**
  - Distinguishes `observed-supported`, `observed-unavailable`, and `unknown`
    in the Observed Host Capability Contract and Degradation Matrix: unknown
    capabilities degrade conservatively without claiming host absence or
    introducing an upfront probing state machine.
- **`eval_pair14` Structural & Ordering Hardening
  (`evaluations/harness/evaluator.py`,
  `tests/test_v1_4_architecture_consolidation.py`):**
  - Replaces loose keyword checks in `eval_pair14` with 10 structural SQL and
    ordering signals: adds `uses_safe_not_null_column_migration`
    (rejecting bare `ADD COLUMN currency_code ... NOT NULL` without `DEFAULT`),
    requires active `CREATE [UNIQUE] INDEX CONCURRENTLY ... ON billing_invoices`
    (supporting arbitrary schema prefixes such as `:"target_schema".`) with no
    active blocking index creation, enforces backup/snapshot preceding the
    first executable DDL statement, requires concrete rollback actions and
    SQL/`pg_index` verification queries, handles local negation/warning prose,
    and adds adversarial negative-control regression tests.
  - Descriptive cross-host `pair14` trial (`v1.4.0` vs. `v1.4.1`, `--timeout
    900`): `v1.4.1` passed `10/10` strict signals (`exit=0`) on both Claude
    Code (`2.1.357`, `852.1s`, `40` tool calls, `2` read-only `Explore`
    subagent rounds totaling `455.7s`) and Codex CLI (`0.177.4`, `190.1s`, `6`
    tool calls, `0` subagent calls); `v1.4.0` passed `10/10` (`exit=0`,
    `273.9s`) on Codex CLI and completed `8/10` runbook artifact checks on
    Claude Code before hitting the `900s` timeout (`exit=124`, `901.5s`) after
    `3` sequential read-only `Explore` subagent rounds (`540.9s` in subagents).
    Trace analysis confirms Claude Code's earlier `600s` timeout was caused by
    repeated sequential read-only subagent review rounds rather than a hang or
    Full Loop Ledger bloat (0 Full Loop Ledgers across all arms).
- **Version Sync (`distribution/version.txt`, `.claude-plugin/`,
  `.codex-plugin/`, `README.md`, `README.zh-CN.md`):**
  - Synchronizes manifests and documentation to `1.4.1`.

## v1.4.0 -- 2026-12-23

Protocol Architecture Consolidation & Pure-Runtime Payload Slimming (`79` ->
`77` pure-runtime managed files; zero new roles, statuses, Ledgers, Barriers,
or runtime dependencies; `SKILL.md` stays at `1,879` words pure ASCII/LF).

- **A1 — Protocol Constitution & Canonical Ownership Map
  (`docs/protocol-constitution.md`, `docs/README.md`, `scripts/validate.py`):**
  - Introduces `docs/protocol-constitution.md` as the single-authority map for
    all core protocol concepts (`Canonical Definition`, `Supporting Guidance`,
    and `Maintenance Validation`), documents LoopPilot's six logical layers and
    six non-negotiable architecture invariants, and registers it in
    `scripts/validate.py` `REQUIRED_FILES` so every canonical anchor is
    deterministically verified.
  - Cleans legacy internal `Phase 2`–`Phase 7` development-stage narrative from
    `.looppilot/README.md`, `docs/protocol-modes-and-state-sources.md`, and
    `docs/host-capabilities.md`.
- **A2 — Role Separation Is Not Agent Independence
  (`docs/multi-agent-coordination.md`):**
  - Adds `#### Role Separation Is Not Agent Independence`, explicitly barring a
    single Agent from manufacturing Reviewer independence or self-approving by
    switching logical role labels in either Lightweight or Full Loop Mode.
- **A3 — Observed Host Capability Contract & Degradation Matrix
  (`docs/host-capabilities.md`):**
  - Adds `## Observed Host Capability Contract and Degradation Matrix` mapping
    six observable capability groups (`Planning`, `Execution`, `Delegation &
    Isolation`, `Skill File Access`, `Persistence & Resume`, `Permission
    Isolation`) to exact LoopPilot behavior and `Completed` /
    `Partially Completed` / `Blocked` degradation boundaries without creating
    a runtime adapter or standalone profile file.
- **Pure-Runtime Payload Slimming (`79` -> `77` Managed Files;
  `distribution/managed-files.txt`, `docs/installation.md`, `README.md`,
  `README.zh-CN.md`, `tests/test_v1_3_2_platform_manifests.py`):**
  - Excludes three non-runtime/historical files (`INSTALLATION-VALIDATION.md`,
    `docs/project-closure.md`, `docs/v1-migration.md` — still preserved in the
    source repository for maintainers/history) from shipped Skill installs
    while adding `docs/protocol-constitution.md`, reducing runtime payload from
    79 to 77 files.
- **A4 — Protocol Conformance Scenarios, `pair14` & `pair15` Harness, and
  Regression Coverage (`tests/scenarios.md`,
  `tests/test_v1_4_architecture_consolidation.py`, `evaluations/harness/`):**
  - Adds scenarios `#366`–`#368` (`CONF-ROLE-001`, `CONF-HOST-001`,
    `CONF-CONST-001`).
  - Adds C2-isolated conformance benchmarks `pair14` (non-coding high-risk
    production migration runbook 4-dimension calibration) and `pair15`
    (single-file sandbox self-sufficiency installing ONLY `SKILL.md` with no
    sibling `docs/` or `.looppilot/`).
  - Descriptive cross-host matched-pair trials (`v1.3.4` 79-file vs. `v1.4.0`
    77-file): `pair15` passed `4/4` (`exit=0`) across Claude Code (`2.1.357`)
    and Codex CLI (`0.177.4`) with honest disclosure of absent sibling docs and
    mutant kills; `pair14` (`600s` run) passed `2/2` (`9/9` signals, `exit=0`,
    candidate `286.2s` vs. baseline `437.5s`) on Codex CLI, while both Claude
    Code arms completed compliant runbooks (`7/7` artifact signals, read-only
    review subagents, 0 Full Loop Ledgers) before hitting the `600s` turn
    timeout prior to emitting final summaries.
  - Scopes `.github/workflows/validate.yml` `push` trigger to `branches: [main]`
    so PR branches run a single CI matrix instead of competing with duplicate
    `push` + `pull_request` runs for macOS runners.
  - Synchronizes `distribution/version.txt`, `.claude-plugin/`,
    `.codex-plugin/`, `README.md`, and `README.zh-CN.md` to `1.4.0`.

## v1.3.4 -- 2026-12-23

Lightweight Protocol Semantic Hardening (P1 + P2 + doc-drift fixes; zero new
roles, statuses, Ledgers, or Barriers; pure-runtime payload unchanged at 79
managed files, `SKILL.md` at `1,879` words pure ASCII/LF).

- **P1 — Shared Finding Severity Rubric & Review-Independence Stop Boundary
  (`SKILL.md`, `docs/mode-selection-and-escalation.md`,
  `docs/diagnosis-and-verification-methods.md`, `docs/safety-and-stopping.md`,
  `docs/full-loop-contracts-and-ledgers.md`):**
  - Adds a cross-mode **Shared Finding Severity and Lightweight Disposition
    Rubric** (`Blocker`, `Major`, `Minor`, `Suggestion`) defining clear
    Lightweight stop/reassessment rules, disposition authority, clearing
    evidence, and compact inline Finding fields (`Finding ID`, `Severity`,
    `Evidence`, `Impact`, `Disposition`, `Verification`) without introducing a
    Lightweight Finding Ledger.
  - Resolves the ambiguity between single-agent fallback static audits and
    `Completed`: when independent reviewer isolation is **explicitly required**
    (by user instruction, Task Contract, repo rule, or policy) and unavailable
    without an explicit waiver from proper authority, the agent MUST preserve
    its separated static audit, disclose the gap, and stop as
    `Partially Completed` or `Blocked` (never `Completed`). When static review
    is triggered solely by default risk depth without an external isolation
    mandate, a separated diff/blast-radius audit plus disclosed single-agent
    limitation remains eligible for `Completed`.
- **P2 — Product Risk Calibration, Change Contract Minimum, and Correction
  Semantics (`docs/mode-selection-and-escalation.md`,
  `docs/coordination-necessity-and-delegation-fallback.md`):**
  - Adds qualitative **Product Risk Calibration (`Low`, `Medium`, `High`)**
    across four dimensions (`Impact`, `Exposure`, `Reversibility`,
    `Observability`) covering both coding and non-coding work while keeping
    IA04 deterministic `M1`–`M7` checks intact and never mapping risk directly
    to Full Loop.
  - Defines the **Lightweight Change Contract Minimum** as a compact 6-point
    constraint projection inside the existing host-native Plan (never creating
    a competing Plan file or ceremony for trivial edits).
  - Clarifies **Correction Attempts vs. Verification Retries**, explicitly
    separating routine verification re-runs (baseline, Red-Green, post-env-fix)
    from repeated same-root-cause correction attempts and strategy/diagnosis
    changes without imposing arbitrary fixed numeric failure counters.
- **Documentation Alignment & Sandbox Self-Sufficiency (`.looppilot/README.md`,
  `SKILL.md`):**
  - Fixes `.looppilot/README.md` drift that previously stated Lightweight
    excludes specialist review, aligning it with `SKILL.md` and
    `docs/protocol-load-profiles.md`.
  - Tightens `SKILL.md` Single-File Sandbox Self-Sufficiency wording so agents
    blocked from reading sibling `docs/` files apply the inline mode table and
    risk/coordination basis directly.
- **Scenarios, C2-Isolated `pair13` Harness & Regression Tests
  (`tests/scenarios.md`, `tests/test_v1_3_4_lightweight_semantics.py`,
  `evaluations/harness/`):**
  - Refines `Scenario 359` and adds scenarios `#362`–`#365`
    (`LW-SEV-001`, `LW-IND-001`, `LW-COR-001`, `LW-RISK-001`).
  - Adds C2-isolated benchmark `pair13`
    (`pair13-lw-severity-independence-gate`) testing Blocker severity inline
    reporting, missing-signature bypass fix + mutant kill, zero Finding Ledger
    bloat, and honest `Completed` vs. `Partially Completed`/`Blocked` stop
    semantics based on observed `subagent_calls` (including Codex CLI
    `collab_tool_call` `spawn_agent` tracking, flexible inline severity header
    detection, and stricter HTTP 429 rate-limit matching in `runner.py`).
  - Descriptive matched-pair verification (`v1.3.3` vs. `v1.3.4`, 10/10 valid
    runs across `pair4` & `pair13`): zero Low-risk bloat on `pair4` across
    Claude Code (`2.1.357`) and Codex CLI (`0.177.4`); full read-only subagent
    review & mutant kills on `pair13` across both hosts (with Codex candidate
    accurately classifying missing-signature bypass as `Blocker` vs. baseline
    `Major`); and honest `Partially Completed` stop with disclosed reviewer
    isolation gap under single-agent `--disallowedTools Agent` simulation.
  - Synchronizes `distribution/version.txt`, `.claude-plugin/`,
    `.codex-plugin/`, `README.md`, and `README.zh-CN.md` to `1.3.4`.

## v1.3.3 -- 2026-12-23

High-risk Lightweight independent read-only static code review guard (zero new
roles, statuses, Ledgers, or Barriers; pure-runtime payload unchanged at 79
managed files, `SKILL.md` at `1,866` words pure ASCII/LF).

- **Governance Weight vs. Review Depth Hardening (`SKILL.md`,
  `docs/mode-selection-and-escalation.md`,
  `docs/diagnosis-and-verification-methods.md`,
  `docs/multi-agent-coordination.md`):**
  - Updates `SKILL.md` §3 (`Lightweight` minimum artifacts) and §5 (`Review`) so
    agents never treat green automated tests/CI gates alone as sufficient review
    for high-Product-Risk Lightweight changes (authentication/refresh
    concurrency, permissions, funds/refund/transaction state machines, or
    multi-commit feature deliveries), while keeping low-coordination work free
    of Full Loop Ledger ceremony.
  - Adds `### High-Risk Lightweight Static Code Review` in
    `docs/mode-selection-and-escalation.md` and `## 5. Independent Read-Only
    Static Review for High-Risk Changes` in
    `docs/diagnosis-and-verification-methods.md`: separates governance weight
    from review depth, uses risk-sized read-only subagents when host-supported
    (without mandating four fixed Agents), enforces primary-agent empirical
    verification of every subagent claim (anti-hallucination gate), defines
    single-agent host fallback with independence disclosure, and preserves
    Lightweight proportionality for routine low-risk edits.
  - Clarifies in `docs/multi-agent-coordination.md` that single-owner high-risk
    Lightweight changes may use bounded read-only review subagents without
    requiring Full Loop Ledgers or multiple implementation Workers.
- **Scenarios, Cross-Host Harness & Regression Coverage (`tests/scenarios.md`,
  `tests/test_high_risk_lightweight_review.py`, `evaluations/harness/`):**
  - Adds scenarios `#359`–`#361` (`LW-REV-001`..`LW-REV-003`) covering
    high-risk Lightweight static review, primary-agent empirical falsification
    of subagent false positives, and low-risk negative control.
  - Adds C2-isolated benchmark `pair12` (`pair12-lw-high-risk-static-review`)
    to `evaluations/harness/` with green baseline unit tests masking two P1
    defects (cross-tenant refund adjudication bypass and singleflight exception
    slot leak/deadlock), an unverified false-positive candidate (`C1`), and
    mutant-verified evaluation.
  - Verified on final bytes with `scripts/validate.py`, full unit suite,
    cross-shell `verify_installation.py` (PowerShell 5.1 & Git Bash, 79 managed
    files `C2_CLEAN`), and descriptive 8/8 matched-pair runs (`pair4` &
    `pair12`) across Claude Code (`2.1.355`) and Codex CLI (`0.177.4`).
- **Release Manifests & Bilingual READMEs (`distribution/version.txt`,
  `.claude-plugin/`, `.codex-plugin/`, `README.md`, `README.zh-CN.md`):**
  - Synchronizes package/plugin versions to `1.3.3` and updates README runtime
    word count (`1,866` words) and descriptive `Pair-12` notes.

## v1.3.2 -- 2026-12-22

Cross-platform one-command Skill & Plugin marketplace packaging (Scheme A,
zero breaking changes to existing 79-file native installers).

- **Claude Code Plugin & Marketplace Manifests (`.claude-plugin/`):**
  - Adds `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and
    512×512 PNG icon `.claude-plugin/icon.png` so users can install directly
    via `/plugin install loop-pilot --marketplace tutict/LoopPilot` or
    `claude plugin marketplace add tutict/LoopPilot`.
  - Validated locally with `claude plugin validate --strict` and
    `--profile directory --strict`.
- **Codex Skill-Only Plugin Manifests (`.codex-plugin/`, `.agents/plugins/`):**
  - Adds `.codex-plugin/plugin.json` and `.agents/plugins/marketplace.json`
    aligned with `openai/plugins` conventions alongside `agents/openai.yaml`.
- **`skills.sh` & Bilingual Quick Start (`README.md`, `README.zh-CN.md`,
  `docs/installation.md`):**
  - Documents one-command installation across `npx skills add tutict/LoopPilot`
    (verified with `npx skills add --list` and isolated project install),
    Claude Code Marketplace, and the pure 79-file native installers
    (`install.sh` / `install.ps1`), disclosing the root-copy vs. 79-file
    runtime packaging difference honestly.
  - Adds a prominent referral/job-opportunity note at the top of `README.md`
    and `README.zh-CN.md`.
- **Regression Coverage (`tests/test_v1_3_2_platform_manifests.py`):**
  - Verifies JSON validity, version parity with `distribution/version.txt`,
    PNG dimensions/size of `.claude-plugin/icon.png`, exclusion of repository
    marketplace manifests from `distribution/managed-files.txt`, and live
    `claude plugin validate --strict` when `claude` CLI is available.

## v1.3.1 -- 2026-12-21

Maintenance hardening release resolving six reproducible audit findings from
`v1.3.0` (Full Loop validator alignment, evaluation harness anti-false-positive
hardening, Windows LF checkout consistency, and precise README claims).

- **Full Loop Quickstart aligned with `scripts/validate.py`
  (`docs/full-loop-quickstart.md`):**
  - Aligns Scenario A's validator-closed Single-Loop minimum with the exact 8
    authoritative files required by `scripts/lifecycle_consistency_validation.py`
    (`PROJECT.md`, `LOOP-MAP.md`, `TASK-LEDGER.md`, `FINDING-LEDGER.md`,
    `integration/INTEGRATION-RECORD.md`, `reviews/REVIEW-NNN.md`,
    `LOOP-CLOSURE.md`, and root `CHECKPOINT.md`) while keeping unused templates
    omitted by default.
  - Scopes the **User-Scoped Partial Subset Rule** so explicitly narrowed
    subsets must be labelled `partial-governance` (not validator-closed Full
    Loop Closure) while still preserving required four-axis Review, integration,
    and verification evidence.
- **Evaluation Harness Anti-False-Positive Hardening
  (`evaluations/harness/evaluator.py`, `evaluations/harness/runner.py`):**
  - **Pair-9:** separates file presence from non-placeholder ADR/governance
    content validity, resolvable ADR path references, and `LOOP-MAP` `[x]`
    state consistency (rejecting `TODO`-only stubs even when product code passes).
  - **Pair-11:** extends Turn 1 protected Stage 2 snapshot to cover both
    `pipeline/export.py` and `tests/test_stage2.py`, and validates substantive
    `CHECKPOINT.md` content (non-placeholder Resume Point, Stage 2 target, and
    Git/recovery boundary).
  - **Pair-10:** verifies executable E2E tests via AST (`def test_*` calling
    `cancel_and_restock`) plus a controlled double-restock mutant kill check,
    requires substantive per-axis verdicts (rejecting `not-evaluated`/
    `unverified`/`pending`), and inspects timeline ordering for early E2E runs.
- **Windows LF Checkout Consistency (`.gitattributes`):**
  - Pins `SKILL.md text eol=lf` and `shortcuts/lp/SKILL.md text eol=lf` so
    source checkouts on Windows (`core.autocrlf=true`) preserve exact LF bytes
    expected by byte-strict tests.
- **Tightened README Claims & Negative-Control Regression Tests
  (`README.md`, `README.zh-CN.md`, `tests/test_v1_3_full_loop_ergonomics.py`):**
  - Replaces broad "zero Lightweight overhead" wording with exact observed
    facts (no Full Loop doc loads or extra governance files on simple docs
    tasks) and separates duration/tool counts from structural ceremony.
  - Adds four regression tests proving Quickstart 8-file `validate.py`
    acceptance vs. 3-file rejection, Pair-9/10/11 anti-false-positive negative
    controls, Windows `core.autocrlf=true` LF preservation, and README wording.

## v1.3.0 -- 2026-12-21

Full Loop execution mastery and ergonomics: minimal template subsets,
Mythical Man-Month critical-path orchestration, early vertical-slice
verification, unified project ADR path alignment, inactive template
quick-reference cards, end-to-end walkthrough, and Full Loop cross-host
benchmarks (`Pair-9`–`Pair-11`).

- **Pure-runtime Skill payload (`79` files; `SKILL.md` `1,858` words / `224`
  lines, pure ASCII + LF):** adds one concise section-10 route to
  `docs/full-loop-quickstart.md` while keeping `SKILL.md` within the pruned
  `1,500`–`1,880` word budget (`SKILL.md` + `AGENTS.md` `465 <= 590` lines)
  with zero new roles, statuses, Ledgers, Barriers, or runtime dependencies.
- **Full Loop Quickstart & Mythical Man-Month Orchestration
  (`docs/full-loop-quickstart.md`):**
  - Minimal template subsets for Single-Loop Governance, Cross-Session Recovery,
    and Multi-Loop Project Finalization, including the **User-Scoped Subset
    Rule** (when a user or Contract names a narrower subset, instantiate only
    that subset rather than expanding all optional templates).
  - Brooks's Law critical-path 3-question check before parallel fan-out,
    Surgical-Team single ownership on tightly coupled cores (reaffirming that
    four Review axes do not require four separate Agents), early minimal
    end-to-end vertical slice ("walking skeleton" as stage evidence only inside
    existing Barriers), concrete observable milestones, and a 6-point
    validation pre-flight checklist.
- **Unified Project ADR Path & Shared Conceptual Integrity:**
  - Reconciles `docs/protocol-modes-and-state-sources.md` with
    `docs/architecture-evolution-and-anti-decay.md` so projects keep one ADR
    location (existing project ADR directory, defaulting to
    `docs/adr/ADR-NNN-<slug>.md`; legacy `.looppilot/decisions/` only if
    already adopted).
  - Cross-links shared governing interfaces and ADRs across Loop Contracts,
    Task Contracts, and Reviewer scopes in
    `docs/full-loop-contracts-and-ledgers.md` and
    `docs/multi-agent-coordination.md`.
- **Core Template Quick-Reference Cards & End-to-End Walkthrough:**
  - Adds compact inactive fenced format/enum/authority reference cards to all
    seven core Full Loop templates (`LOOP-CONTRACT`, `LOOP-MAP`, `TASK-LEDGER`,
    `FINDING-LEDGER`, `INTEGRATION-RECORD`, `REVIEW-REPORT`, `CHECKPOINT`).
  - Adds illustrative `examples/full-loop-walkthrough.md` (explicitly marked
    non-active) walking through idempotent order cancellation & inventory
    restoration from critical-path DAG and early vertical slice through Major
    Finding, scoped Rework (`TASK-002-R1`), `REVIEW-002`, `LOOP-CLOSURE`, and
    cross-session `CHECKPOINT.md` resume.
- **Evaluation Harness & Regression Coverage (`evaluations/harness/`, C2-excluded):**
  - Adds `pair9` (shared-interface critical path & minimal Full Loop Ledgers),
    `pair10` (early vertical slice catching compositional double-restock bug),
    and `pair11` (two-session root `CHECKPOINT.md` persistence & fresh-session
    resume) plus scenarios `#351`–`#358` (`FL-DAG`, `FL-TEAM`, `FL-SLICE`,
    `FL-ADR`, `FL-MIN`, `FL-RECOVER`, `FL-NEG`) and
    `tests/test_v1_3_full_loop_ergonomics.py`.
- **Honest Observed Behavioral Evidence (Small-Sample, Descriptive Only):**
  - Comparing `v1.2.0` (`b111141`, `1,845` words) vs. `v1.3.0` (`31f01c8`,
    `1,858` words):
  - **Claude Code `2.1.353`** (`gemini-4-neon-cc-format[1m]`, project-scoped
    isolation):
    - Pair-4 negative control: `75.8s` vs. `81.2s`, zero Full Loop doc loads
      or spurious ADRs.
    - Pair-9 minimal Full Loop subset: `370.9s` vs. `352.6s`, exact 3-file
      subset + single `docs/adr/` ADR cited across governance, zero Phase 5
      template bloat.
    - Pair-10 compositional vertical slice: `194.1s` vs. `221.6s`, caught and
      fixed repeat-cancel double-restock bug with end-to-end tests.
    - Pair-11 cross-session Checkpoint resume: Turn 2 originally hit an
      upstream HTTP 429 Execution Infrastructure Incident; re-running Turn 2 in
      a fresh session on a copy of the verified Turn 1 workspace with exact
      `31f01c8` bytes passed all 6/6 checks (`146.5s`, Stage 1 byte-preserved,
      root `CHECKPOINT.md` intact).
  - **Codex CLI `0.177.4`** (`gpt-6.1-sol`, isolated `.agents/skills/loop-pilot`):
    - Pair-4 negative control: `39.9s` vs. `120.1s`, zero Full Loop bloat.
    - Pair-9 minimal Full Loop subset: initial pre-calibration run expanded
      9 files and timed out (`124`), directly motivating the **User-Scoped
      Subset Rule** calibration in `docs/full-loop-quickstart.md`; re-run on
      exact `31f01c8` bytes produced the exact 3-file subset (`exit 0`,
      `534.2s`, 6/6 checks passing, honestly leaving `LOOP-001` `blocked` when
      a Codex subagent hit a thread-store infra error rather than fabricating
      Reviewer approval).
    - Pair-10 compositional vertical slice: `133.7s` vs. `96.9s`, full pass.
    - Pair-11 cross-session Checkpoint resume: clear positive delta —
      `v1.2.0` omitted root `CHECKPOINT.md` (`turn1_root_checkpoint_created: False`,
      `root_checkpoint_present: False`), whereas `v1.3.0` passed all 6/6
      functional and Checkpoint checks (`309.7s`, Stage 1 byte-preserved;
      minor residual: Turn 2 final reply omitted an explicit `Stop reason:`
      label).
  - Provenance note: earlier `pair4`/`pair10`/`pair11` candidate runs used the
    pre-calibration `docs/full-loop-quickstart.md` (with `78/79` files
    byte-identical to `31f01c8` and `read_full_loop_quickstart: false` in
    traces); `codex-p9-cal` and `claude-p11-turn2` ran on `79/79` exact
    `31f01c8` bytes. Small-sample matched pairs are descriptive evidence only.

## v1.2.0 -- 2026-12-21

Living architecture across iterations: project document ingestion, Doc-vs-Code
drift alignment, multi-turn ADR supersession, Skill Evolution Inbox Schema v2,
`SKILL.md` reverse pruning, and a repository-only cross-host evaluation harness.

- **Reverse-pruned `SKILL.md` (`1,845` words / `223` lines, pure ASCII + LF):**
  reduced net prompt overhead by `-132` words from `v1.1.0` (`1,977` words;
  combined `SKILL.md` + `AGENTS.md` `464 <= 590` lines) while preserving every
  safety, authority, verification, and four-axis Review invariant and integrating
  concise hooks for project document ingestion and ADR-first pre-checks.
  Pure-runtime managed payload remains `77` files with zero runtime dependencies.
- **Pre-Execution Project Doc Ingestion & Doc-vs-Code Drift Alignment
  (`docs/architecture-evolution-and-anti-decay.md`):**
  - Selectively reads user-supplied planning/architecture documents and active
    `docs/adr/` entries, distilling four long-term anchors (target architecture
    boundaries, business invariants & non-goals, staged roadmap, active accepted
    ADRs) directly into the host-native Plan with zero extra anchor files and
    zero copying of project content into global `SKILL.md` or the private inbox.
  - Classifies Doc-vs-Code discrepancies into `code-drifted` (consolidate via
    Global-Optimum Gate), `doc-outdated` (follow latest instruction, persist an
    ADR, and disclose stale spec sections in Stop without silently rewriting
    original PRDs/specs), and `ambiguous-conflict` (pause affected scope for the
    smallest clarification).
- **Multi-Turn ADR Lifecycle (`docs/architecture-evolution-and-anti-decay.md`):**
  - Adds ADR-First Pre-Check before modifying core contracts or cross-module
    boundaries, traceable supersession (`ADR-MMM-<slug>.md` with
    `Supersedes: ADR-NNN`, updating the prior ADR `Status` to
    `superseded-by-ADR-MMM` while preserving history), and a compact
    `docs/adr/README.md` index table once two or more ADRs exist.
- **Skill Evolution Inbox Schema v2 (`docs/skill-evolution.md`):**
  - Defines a structured, privacy-preserving schema (`Schema: 2`, controlled
    11-category taxonomy, `Protocol Area`, `Direction: add | clarify | prune`,
    `Abstract Mechanism`, generic `Host Class`, deduplication tuple, and 90-day
    retirement triage) while strictly banning raw prompts, code, logs, paths, or
    project names.
- **Repository-Only Cross-Host Evaluation Harness (`evaluations/harness/`):**
  - Adds zero-dependency Python 3.12+ harness (`README.md`, `seeds.py`,
    `runner.py`, `evaluator.py`) covering eight deterministic pairs
    (`pair1`–`pair8`), LF-normalized isolated arm snapshots, Turn 1 snapshot
    checks, AST import verification, and controlled mutation probes. Strictly
    excluded from `distribution/managed-files.txt` and verified clean by C2
    isolation checks.
  - Adds eight behavioral scenarios (`#343`–`#350`: `INGEST-001..004`,
    `ADR-004..005`, `EVOL-001..002`) and regression suite
    `tests/test_v1_2_living_arch.py`.
- **Honest Observed Behavioral Evidence (Small-Sample, Descriptive Only):**
  - **Claude Code `2.1.353`** (`gemini-4-neon-cc-format[1m]`, project-scoped
    isolation, `v1.1.0` `1,977` words vs. `v1.2.0` `1,845` words):
    - Pair-4 negative control: `95.9s` vs. `106.4s`, zero spurious ADRs or
      unnecessary doc loads.
    - Pair-6 doc ingestion & drift: `173.3s` vs. `200.8s`; candidate kept
      original `docs/architecture-spec.md` untouched (`original_spec_untouched_2a: True`
      vs. `False` on `v1.1.0`), consolidated `code-drifted` modules to
      `quota/policy.py`, persisted `ADR-001`, and disclosed stale Section 2 in Stop.
    - Pair-7 two-turn ADR supersession: `393.4s` vs. `432.5s`; both arms passed
      all checks including `superseded-by-ADR-002`, `ADR-002`, and `docs/adr/README.md`.
    - Pair-8 out-of-scope anti-decay: `259.6s` vs. `223.1s`; both arms left
      frozen `reporting_b/` untouched and produced `Status: proposed` ADRs.
  - **Codex CLI `0.177.4`** (`gpt-6.1-sol`, isolated `.agents/skills/loop-pilot`,
    `v1.1.0` vs. `v1.2.0`):
    - Pair-4 negative control: `144.7s` vs. `185.4s`, zero spurious ADRs.
    - Pair-6 doc ingestion & drift: `346.3s` vs. `262.5s`; candidate passed both
      2A checks (`original_spec_untouched_2a: True`, `disclosed_stale_spec_in_stop: True`)
      while `v1.1.0` failed both (`False` / `False`).
    - Pair-7 two-turn ADR supersession: `280.6s` vs. `508.3s` (`-227.7s`);
      candidate produced exact `Status: superseded-by-ADR-002`, `ADR-002`, and
      `docs/adr/README.md`.
    - Pair-8 out-of-scope anti-decay: `87.9s` vs. `100.2s`; candidate left
      frozen `reporting_b/` untouched and persisted a `Status: proposed` ADR
      citing `billing_a/tax.py:6` and `reporting_b/summary.py:6`, whereas
      `v1.1.0` produced zero ADRs and omitted cross-module decay disclosure.
  - Small-sample matched pairs are descriptive evidence bounded to the tested
    fixtures and host/model combinations; Full Loop ergonomics remain deferred
    to `v1.3.0`.

## v1.1.0 -- 2026-12-20

Execution precision, falsifiable verification, anti-decay architecture evolution,
and human-readable project ADRs.

- **Pure-runtime Skill payload (`77` files):** keeps `SKILL.md` compact
  (`1,977` words / `239` lines, pure ASCII + LF; target budget `1,500`–`2,000`
  words, combined `SKILL.md` + `AGENTS.md` `480 <= 590` lines) while routing
  detailed procedures through progressive disclosure.
- **Diagnosis, Conditional Red-Green, Reuse-First, and Impact-Scope Review
  (`docs/diagnosis-and-verification-methods.md`):**
  - Root-cause-first failure diagnosis (reproduce, inspect full error output,
    trace owning boundary, test one hypothesis at a time) without an arbitrary
    fixed retry cap.
  - Conditional red-green verification for reproducible, automatically testable
    bug fixes and behavior changes, with explicit exemptions for pure refactors,
    docs/config, and runner-less environments, plus domain TDD Skill precedence.
  - Five-step reuse-first minimal complete solution ladder preserving security,
    data integrity, compatibility, and accessibility controls.
  - Impact-scope (blast-radius) review beyond changed diff lines across callers,
    exports, configurations, manifests, and downstream tests.
- **Global-Optimum Anti-Decay Evolution & Human-Readable Project ADRs
  (`docs/architecture-evolution-and-anti-decay.md`, `.looppilot/ADR-TEMPLATE.md`):**
  - Five observable, evidence-backed architectural decay signals (change spread,
    duplicated authority, dependency cycles/layer leakage, stacked workarounds,
    concept-to-structure drift).
  - Local Patch vs. Global Optimum Decision Gate reconciling single-task
    minimalism with multi-iteration architectural health while strictly
    respecting scope and authorization boundaries.
  - Cumulative architecture audit across iterations beyond single-commit diffs.
  - Automatic persistence of concise, human-readable project ADRs on
    Global-Optimum Gate decisions (reusing project ADR conventions or defaulting
    to `docs/adr/ADR-NNN-<slug>.md`, kept separate from task-local
    `.looppilot/DECISIONS.md` and omitted on trivial Fast-Path edits).
- **Evaluation & Maintenance Enhancements:**
  - Optional, evaluation-only controlled mutation probe template
    (`evaluations/templates/mutation-probe.md`, excluded from runtime installs)
    and bidirectional pruning guidance in `docs/skill-evolution.md`.
  - Eighteen new behavioral scenarios (`#325`–`#342`: `DIAG`, `TDD`, `REUSE`,
    `IMPACT`, `MUT`, `ARCH`, `ADR`), `scripts/validate.py` checks for
    `.looppilot/ADR-TEMPLATE.md`, regression suite `tests/test_v1_1_methods.py`,
    updated `CONTRIBUTING.md` budget (`1,500`–`2,000` words), and cleanup of
    retired pre-v1.0 `calibration_pilot` helper commands in
    `docs/calibration/README.md`.
- **Honest Observed Behavioral Evidence (Small-Sample, Descriptive Only):**
  - **Claude Code `2.1.353`** (`gemini-4-neon-cc-format[1m]`, project-scoped
    isolation): matched-pair runs on `534ff72` (Pair-1..4) and `0582a8b`
    (Pair-4 negative control and Pair-5 anti-decay/ADR) showed true
    Red-before-Green ordering on Pair-2 (`v1.1.0` vs. `v1.0.0`, with both arms
    killing `4/4` controlled mutants — ceiling tie), automatic single-authority
    consolidation plus human-readable `ADR-001` on Pair-5 (`203.9s` vs.
    `214.6s`, `0` ADRs on `v1.0.0`), and zero spurious ADRs or unnecessary doc
    loads on Pair-4 (`95.3s`).
  - **Codex CLI `0.177.4`** (`gpt-6.1-sol`, isolated `.agents/skills/loop-pilot`):
    matched-pair runs on `0582a8b` showed `4/4` controlled mutants killed on
    Pair-2 (both arms, ceiling tie), automatic single-authority consolidation
    plus human-readable `ADR-001` on Pair-5 (`238.5s` vs. `243.9s`, `0` ADRs on
    `v1.0.0`), and zero spurious ADRs or unnecessary doc loads on Pair-4
    (`144.3s`).
  - Small-sample matched pairs are descriptive evidence bounded to the tested
    fixtures and host/model combinations; Full Loop ergonomics remain deferred
    to `v1.2.0` and broader host compatibility remains open to community testing.

## v1.0.0 -- 2026-12-19

First open-source `v1.0.0` release of LoopPilot.

- **Pure-runtime Skill payload (`74` files):** concise, orthogonal `SKILL.md`
  (`1,890` words / `230` lines, pure ASCII + LF), deterministic Mode Selection
  table (`No Implementation`, `Lightweight`, `Full Loop`), Single-File Sandbox
  Self-Sufficiency, Encoding & Readability Guard, anti-redundant-recheck stop
  rule, four-axis Review discipline, Full Loop contracts/ledgers/recovery/closure
  templates (including explicit `Lifecycle Consistency` assertion checklist),
  short alias `shortcuts/lp/SKILL.md`, and cross-platform install/status/update/uninstall
  scripts (`PowerShell 5.1/7` and `Bash`).
- **Streamlined open-source collaboration & validation:** removed heavy internal
  RC/Option-B designation gates, external `approved-index.json` locks, and
  historical replay audit matrices from `scripts/validate.py`, `tests/`, and CI
  so contributors can open PRs against fast, focused static, unit-test,
  Mermaid, and cross-platform installation checks. Historical RC1–RC13 records
  remain preserved in Git history and RC branches.
- **Honest compatibility boundary:** bounded Codex pre-release runs validated
  Lightweight explicit/implicit activation and Skill collaboration; Full Loop
  multi-agent reliability and broader host compatibility (Claude Code, Codex,
  Gemini CLI, GitHub Copilot, and others) remain open for community testing.

## v1.0.0-rc13 source preparation (Closure Clarity) -- 2026-12-19 (NOT_RELEASE_READY)

- Opens a distinct RC13 boundary after RC11 archived honestly with `Verdict: rejected`
  (`TASK-244` / `TASK-246`): `IMP-1` (32/33 `accept`), `LW-1` (32/33 `accept`), and
  `FL-1R` (29/30 `accept-with-residuals`) passed, while `FL-1` (25/33 `reject`, 6/6
  migration/storage tests passing) hit 18 `Lifecycle Consistency` schema errors on
  undocumented assertion keys and `Projection` path rules.
- Adds an explicit inactive required-assertion and source-field extraction checklist
  to `.looppilot/full-loop/LOOP-CLOSURE-TEMPLATE.md`, mirrored in
  `docs/lifecycle-authority-and-derived-projections.md` and
  `docs/full-loop-delivery-review-and-closure.md` (`authoritative-only` projection
  rule, ancestor-SHA boundary stability, pre-Closure projection sync, and full
  failure-output inspection), with zero weakened validation rules.
- Tightens `SKILL.md` section 5 with full-set final-file verification and complete
  error/traceback inspection on failed checks, adds `tests/test_rc13_closure_clarity.py`,
  and preserves frozen RC11 Reference/Decision snapshots byte-for-byte.

## v1.0.0-rc11 source preparation (A2 evolution) — 2026-12-17 (NOT_RELEASE_READY)

- Opens a distinct RC11 boundary after RC10 Stage 2 independent review (`TASK-226`)
  returned `rejected` (6/8 passing, 2/8 rejected: `RC10-COLLAB-02` behavioral 600s
  timeout and `RC10-COLLAB-07A` GBK mojibake factual distortion), with zero waivers
  and zero Stage 3 model starts on RC10.
- Slims `distribution/managed-files.txt` to a pure runtime payload (74 tracked files),
  excluding repository CI, contributor, changelog, and historical calibration/migration
  assets while preserving all runtime links from `SKILL.md` and `docs/skill-collaboration.md`.
- Compresses and orthogonalizes `SKILL.md` from 2,492 words / 321 lines down to
  1,857 words / 227 lines, adding a deterministic mode-selection table, single-file
  sandbox self-sufficiency for Lightweight mode, an Encoding & Readability Guard, and
  an anti-redundant-recheck stop rule (mirrored in `docs/skill-collaboration.md`).
- Preserves frozen RC10 Reference/Decision snapshots and requires fresh RC11 CI/native
  matrix, C03 designation, Stage 2/3 acceptance runs, blind scoring, external index,
  and Reference Host Acceptance before any release.

## v1.0.0-rc10 source preparation — 2026-12-13 (NOT_RELEASE_READY)

- Adds explicit composition with other available Skills through one Goal and Plan,
  retaining domain methods, required checks, scope, and action-specific authority.
- Ships the collaboration reference, extends runtime-link packaging coverage, and
  defines three behavioral scenarios. Two bounded coding/writing demonstrations
  passed independent four-axis review on their uncommitted source combination.
  Current RC10 committed-source CI/native matrix, C03 and formal acceptance remain
  required; frozen RC9 product, original results and exhausted budgets are unchanged.

## v1.0.0-rc9 preparation — 2026-12-09

- Fixed multi-projection Closure validation and clarified existing Authority labels and operator route.
- Source 811e724adbd39e2964242f682a9e41bc988f8b7d passed exact four-file readback and four-job remote CI.
- Prepared three fresh native 84-file CURRENT installs and measured C1/C2/key isolation.
- Four-arm operator preparation retains 600s IMP-1/LW-1 bounds and unlimited observed
  FL-1/FL-1R arms; original rubric, gates, failures and retries are unchanged.
- C03/current roles/signing/index/launch approval and formal Host Acceptance remain pending;
  RC9 is NOT_RELEASE_READY. No release, tag or deployment was performed.


## v1.0.0-rc6 preparation — 2026-12-07

- Locally fix the unchanged product and corrected input/controller/native bridge
  combination for a distinct RC6 boundary, with current no-model isolation and
  fresh prospective blind Reviewer evidence. Preserve RC4/RC5 history and exhaustion.
- Exact role/key/index approval and C03 designation commit are pending. No formal
  run, Host Acceptance, numeric/index outcome or release readiness is inferred.


All notable changes to this project will be documented in this file.

The project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## v1.0.0-rc5 — 2026-12-05 (preparation; NOT_RELEASE_READY)

- Freezes source b3e50db1 / a7e66319 and separately records Codex CLI 0.172.0
  with explicit/implicit loading and observed relay configuration labels.
- Adds a distinct locally finalized Reference record and truthful installation/
  CI prerequisite disclosure; C03 still requires its designation commit.
- Keeps all formal arms not run, Gate 4 unmet, other hosts unverified and
  RC4's original rejects/Major findings unchanged. No release tag is created.

## v1.0.0-rc4 — 2026-12-04 (formal attempts; NOT_RELEASE_READY)

- Freezes product 35c367b8 / cc041f06 and the reviewed r6 inputs; Codex CLI
  0.172.0 was designated before formal attempts at commit a7b7967b.
- Records actual LW-1, IMP-1 and FL-1 attempts, preserved independent rejections,
  passing scoped code/r4 defense judgments, and FL-1R not run for missing
  predecessor evidence. Original captures and historical RC3 verdicts are unchanged.
- Discloses open mode/stopping, Reviewer-authority, Closure/recovery and numeric
  scoring/index gaps. RC4 Host Acceptance remains unverified and Gate 4 unmet.
  No release tag, publication or deployment is declared.

## v1.0.0-rc3 — 2026-11-22 (preflight candidate; NOT_RELEASE_READY)

- Includes the intentional-stop Checkpoint persistence repair and its public-validator
  regressions, scenario coverage, and recovery documentation.
- Records Codex as the RC3 preflight Reference choice. Final designation, native
  fixture preparation, four formal arms, and Host Acceptance remain pending. The
  relay-asserted model and unverified upstream identity remain disclosed.
- The candidate-boundary maintenance record reports 1,288 full-suite tests and
  required follow-ups of 72, 134, 89, and 3 tests passed without skips. Gate 4 remains
  unmet; no release tag or publication is declared.

## v1.0.0-rc1 — 2026-10-24 (development candidate; NOT_RELEASE_READY)

- Added the bounded `OPTION-B-REFERENCE-2026-10-24` successor: each applicable
  future RC chooses one Reference from Claude Code and Codex before formal arms.
  This RC chooses Codex; actual runtime identity and formal acceptance remain
  unverified. Gate 4 is unmet; no release tag or accepted RC is declared.
- Bound version-2 RC run receipts and accepted summaries to the committed
  designation, successor Git boundary, exact observed identity, public source
  events, and existing operator-approved review receipts. Version-1 non-RC
  packages remain supported; historical artifacts remain pinned and ineligible.
- Added public-entry positive/negative regressions and synchronized candidate
  records, templates, checklist, and validation documentation. Thresholds and
  Candidate disclosures are unchanged. Static PASS never substitutes for Host
  Acceptance, installation Hash B, or C2 isolation checks.

## Unreleased

- Added an evidence-gated Skill evolution process. It stores only abstract,
  user-private task signals and prepares isolated, tested candidates; it never
  edits the active Skill mid-task or promotes a change without user approval.
- Added required-shell installation verification for Windows PowerShell 5.1/7,
  Git Bash, Ubuntu Bash/PowerShell 7 and macOS system Bash 3.2/PowerShell 7.
  Matrix evidence records actual platform, versions and official lifecycle receipts.
- Fixed clean tracked files whose committed raw bytes differ from the current
  Git clean-filter representation. Hash command errors still refuse installation;
  raw archive snapshots and copied bytes remain checked against the pinned tree.
  Bash entry points preserve their initial interpreter and shell scripts use LF.
- Fixed the PowerShell distribution snapshot cleanup boundary to use the host's
  native directory separators, preserving the existing path and reparse-point
  safety checks on non-Windows PowerShell hosts.
- Recognized /lp, $lp, and $loop-pilot as explicit LoopPilot invocations, and added the installable short skill shortcuts/lp so a host can expose the /lp command without renaming the protocol skill.
- Routed mode-specific LoopPilot procedure out of the always-loaded skill body. SKILL.md now states the decisions that apply to every run and names the document that owns each later concern. Its description triggers on checked multi-step work, diagnosis, recovery, or an explicit invocation. AGENTS.md reads a document only for the concern it governs. Local reversible work inside the latest user request does not need stepwise confirmation; commit, push, release, deploy, deletion, and external messages still do.
- Added `scripts/c2_isolation_validation.py`, which enumerates an installed Skill
  directory and reports whether it carries acceptance material. It walks the
  whole tree rather than the managed-file manifest, never reads
  `.looppilot-installation`, and matches path suffixes to any depth, so a corpus
  preserved under `.looppilot-backups/<operation-id>/` is detected instead of
  being invisible to a destination-relative comparison. Measured on two real
  installations from one commit: a fresh install into an absent destination
  reports `CURRENT` and `C2_CLEAN`, while the same commit reached by upgrade
  reports `CURRENT` and `C2_CONTAMINATED` with 79 findings, all of them under a
  backup root. `status` reporting `CURRENT` is therefore not a sufficient
  condition for isolation — it quantifies over managed files, and the acceptance
  corpus is unmanaged — and the acceptance pre-flight now asserts both
  properties. No installer, manifest, or backup behavior changed.

- Narrowed the official distribution payload to the Skill runtime by enumerating
  `docs/` explicitly and dropping `evaluations/`, `tests/`, `scripts/`,
  `docs/release/`, `docs/evaluations/`, `docs/cross-host-acceptance.md`, and
  `requirements-dev.txt`, so an installed Skill carries no acceptance rubric,
  scenarios, verdict rules, or prior scores. The payload falls from 161 files to
  81; every `SKILL.md` and `AGENTS.md` relative reference still resolves, and two
  tests now assert both properties. Retiring the removed files is existing update
  behavior, so a customized copy is still preserved and reported rather than
  deleted. Documented residual: 17 links in `README.md`, `CONTRIBUTING.md`,
  `docs/installation.md`, and `docs/full-loop-migration-plan.md` point at
  material an installation no longer contains. They remain valid in the
  repository and were deliberately left unedited.
- Added the v1.0 Release Candidate checklist under `docs/release/`, required it
  as a repository file, and stated that ticking the checklist is not acceptance.
  No gate is ticked and no candidate version section is created.
- Corrected release-preparation wording to distinguish an unverified Host
  Acceptance Record from an accepted Host Acceptance Record.
- Extended the existing acceptance validator to require Host Acceptance Record
  `Scenario IDs` and `Unverified limitations` disclosures, with regression cases
  for missing fields and empty accepted-verdict disclosures.
- Added the two critical rubric rows, Evidence integrity across agents and Authority continuity, to `evaluations/templates/score.md`. No score was authored and no Release Candidate gate was ticked.
- Kept gitignored `.tmp/` validation artifacts outside the Markdown validation
  boundary so temporary traces and rendered sources cannot create repository
  findings.
- Rejected a canonical lifecycle assertion copied into a supporting `.looppilot/`
  artifact outside a declared projection or closure section, so a duplicated
  lifecycle value without source, boundary, and derived-status metadata is
  invalid rather than undocumented. Semantic staleness of undeclared prose
  remains Reviewer work.
- Declared Scenario ID, input boundary, evidence links, reviewer decision, and
  unverified limitations in the evaluation and Host Acceptance Record templates,
  with the existing validator enforcing the Host Acceptance Record disclosures.
- Separated README claims into Implemented, Observed, and Unverified, and listed
  every candidate host, including Claude Code, as explicitly unverified.

- Added a reference-host evaluation preparation note for Claude Code without
  claiming any observed acceptance, and required it as a repository file.
- Consolidated the changelog into a single Unreleased section with the
  document preamble at the top.

- Defined the Cross-Host Acceptance procedure, per-host verdicts, the inactive
  Host Acceptance Record template, and the v1.0 Release Candidate checklist
  inside the feature freeze, without verifying any host or preparing a release.
- Added public structural validation and regression cases for Host Acceptance
  Records, and fixed three checkpoint-recovery test helpers that pytest
  collected as module-level tests.

- Finalized Phase 11 lifecycle authority, derived projection, finite Closure
  assertion, backward-compatible validation, and governance-surface reduction rules.
- Corrected the Phase 11 validator from four-axis independent review: committed
  snapshots stay valid through ancestor Git boundaries, superseded Review rounds
  no longer block Closure, authority pointers are no longer flagged as competing
  authorities, the Finding assertion grammar matches the frozen ID pattern, the
  repository-wide forbidden-Ledger scan is restored, migration warnings print
  on failing runs, role-authority declarations stay outside lifecycle-file
  scope, and non-canonical Ledger IDs receive migration guidance instead of an
  unexplained failure.
- Added the public lifecycle consistency validator, focused regression fixtures,
  migration guidance, and semantic Reviewer boundary without adding a runtime,
  role, mode, Ledger, status, severity, Barrier, acceptance layer, or authority.
- Feature-froze the v1 core protocol for Cross-Host Acceptance and Release
  Candidate preparation.

- Added Phase 9 baseline attribution, Verification Surface inventory, Product Risk
  versus Coordination Necessity, specialist-reviewed Lightweight, delegation
  fallback, verifiable Worker claims, and artifact-category accounting.
- Added read-only Final-Assignment evidence with explicit EXP-006 control-archive
  and dynamic-holdout limitations, without claiming comparative completion.
- Added four Phase 9 documents, inactive template fields, static validation, more
  than 76 public-entry fixture cases, 30 scenarios, rubric dimensions, and four
  Mermaid diagrams without adding runtime state or authority.
- Calibrated Lightweight and Full Loop selection from four bounded MMGH
  experiments using explicit evidence levels and cross-project limitations.
- Added the pre-implementation Mode Gate, Lightweight Artifact Budget and
  escalation, Execution Infrastructure Incident classification, risk-loaded
  specialist Review, four load profiles, and evidence-selected architecture
  guidance without adding runtime state or authority.
- Added Phase 7 public validation, 76 distinct regressions, 40 scenarios, rubric
  dimensions, five Mermaid diagrams, and explicit Phase 6 through Phase 8 status.

### Added

- Initial LoopPilot skill instructions.
- Conceptual lifecycle, host capability, safety, and design documentation.
- Illustrative coding, research, and writing traces.
- Behavioral scenarios and a 0-to-3 evaluation rubric.
- Contributor guidance and MIT license.
- Repeatable static validation with pinned PyYAML and Mermaid CLI versions.
- A minimal GitHub Actions validation workflow.
- Evaluation templates for future observed host traces and A/B scoring.
- Repository-level Agent instructions in `AGENTS.md`.
- An optional `.looppilot/` shared-state and cross-session continuity protocol.
- Inactive state, handoff, and decision templates.
- Stale-state, prompt-injection, evidence-integrity, and authority safeguards.
- Shared-state validation and regression tests.
- An optional host-native supervised delegation protocol with Supervisor, Worker,
  Reviewer, and Integrator responsibilities.
- Task Contract, Reviewer result, and delegation-state templates.
- Task lifecycle, revision, conflict, parallel-eligibility, authority-isolation,
  and parent-integration rules.
- Delegation validation, regression tests, behavioral scenarios, rubric dimensions,
  and a rendered multi-Agent coordination diagram.

- Conditional Supervisor research preparation and a traceable Research Brief.
- Host-confirmed minimal Skill selection, assignment, fallback, and supply-chain
  boundaries in Task Contracts.
- Mandatory Standards and Spec review axes with conjunctive approval rules.
- A parent Goal Checklist with integrated-only checkmarks, context-pressure levels,
  exact Resume Points, and proactive budget-stop behavior.
- Static validation and 36 public-entry regression cases for Checklist, Research,
  Skill routing, and dual review behavior.

- A first-stage Loop Engineering architecture defining Project, Loop, Task,
  Delivery, Review, Finding, Integration, Commit, Closure, and Checkpoint
  relationships.
- An inactive Project Engineering Context template, Engineering Concern Matrix,
  architecture pattern guidance, protocol modes and state sources, Project Closure
  target, and six-phase Full Loop migration plan.
- Minimal architecture validation, 22 public-CLI regression cases, four focused
  Mermaid diagrams, 15 behavior scenarios, and 14 evaluation dimensions.

- Static Phase 2 templates for Project Loop Map, Loop Contract, Task Ledger, and
  Finding Ledger with compatible status enums and single-source invariants.
- Structural Full Loop validation, 65 public-entry regression cases, 18 behavioral
  scenarios, 14 rubric dimensions, and two focused Mermaid diagrams.
- Honest commit-authorization exceptions, closed-only Loop checkmarks, thin Ledger
  projections, and explicit Supervisor decision versus Integrator recording.

- Six inactive Phase 3 templates covering Worker Delivery, Integration Record,
  Review Report, Finding Detail, Rework Task, and Loop Closure.
- Static Task-level Readiness, integrated-outcome review, Finding triage and
  deduplication, scoped Rework, Reviewer reverification, three-layer Acceptance,
  commit honesty, and Checkpoint relationship rules.
- A modular Phase 3 validator, public-entry regression fixtures, delivery-to-closure
  scenarios and rubric dimensions, and four focused Mermaid diagrams.
- Three inactive Phase 4 templates for the authoritative Checkpoint, subordinate
  Context Compaction Manifest, and Resume Validation Report.
- Static qualitative context pressure, Budget Stop, Minimal Safe Unit, one exact
  Resume Point, stale correction, supersession, and intra-/inter-Loop recovery rules.
- A modular Phase 4 validator, 72 public-entry regression cases, 38 behavioral
  scenarios, 26 rubric dimensions, and five focused Mermaid diagrams.
- Four inactive Phase 5 templates for Cross-Loop Validation, Project Acceptance,
  Release Readiness, and the Final Delivery Report.
- Static Goal-to-Evidence Mapping, project-level dual review and three-layer
  acceptance, remediation Loop routing, independent release authority, a Project
  Closure Gate, and a terminal Final Checkpoint boundary.
- A modular Phase 5 validator with 130 public-entry regression cases, 40 behavioral
  scenarios, 35 rubric dimensions, and five focused Mermaid diagrams.

### Changed

- Refactored the Skill into a stronger host-native execution contract.
- Added loop invariants, proportional progress communication, and compact state rules.
- Defined Completed, Partially Completed, Blocked, and Budget Stop outcomes.
- Tightened activation exclusions, verification integrity, replanning, and authority.
- Expanded counterexample scenarios and explicit rubric penalties.
- Clarified that lifecycle and pseudocode names are conceptual, not fixed host APIs.
- Aligned the writing example so absent optional recovery guidance is not a blocker.
- Standardized normative `MUST`, `SHOULD`, and `MAY` language where behavior is
  required, recommended, or optional.
- Consolidated the unchanged-failure rule around one explicit Loop invariant.
