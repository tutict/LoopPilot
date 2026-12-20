# Architecture Evolution, Anti-Decay, and Decision Records

Single-task minimalism prevents speculative over-engineering, but repeating
locally minimal patches across many iterations causes architectural decay. This
guide keeps iterative changes aligned with a **globally optimal architecture**
and ensures material structural choices are automatically captured in concise,
human-readable Architecture Decision Records (ADRs).

Load this guide when modifying core business rules, shared interfaces or data
contracts, cross-module boundaries, high-churn modules, or when structural
decay signals appear. It adds no runtime, role, Ledger, Review axis, or
authority beyond the latest user instruction.

## 1. Five Observable Architectural Decay Signals

Diagnose architectural health from directly observable code and history facts
(`file:line`, dependency edges, and git history), never from arbitrary
universal scores. Watch for five concrete decay signals:

1. **Change Spread (Shotgun Surgery):** one cohesive business change repeatedly
   forces coordinated edits across multiple modules that should be decoupled,
   or mirrors the same conditional branch/enum across unrelated layers.
2. **Responsibility Duplication & Authority Split:** the same business rule,
   validation policy, or state truth is implemented or patched in two or more
   places that can drift out of sync.
3. **Dependency Cycle & Layer Leakage:** lower layers depend upward on callers,
   presentation/UI layers absorb domain invariants or infrastructure details,
   or modules form circular imports/dependencies.
4. **Patch & Temporary-Exception Stacking:** new special-case branches,
   compatibility shims, or long-lived workarounds are stacked onto earlier
   workarounds, making control flow fragile or hard to reason about.
5. **Concept-to-Structure Drift:** module boundaries or public interfaces no
   longer match current business invariants, forcing new features to route
   around outdated abstractions.

## 2. Local Patch vs. Global Optimum Decision Gate

Reconcile single-task proportionality with long-term architecture health before
editing code:

- **Fast Path (Localized Minimal Fix):** if the change stays strictly inside
  one cohesive responsibility, triggers none of the five decay signals, and
  does not alter core contracts or cross-module boundaries, apply the smallest
  complete fix per
  [diagnosis and verification methods](diagnosis-and-verification-methods.md)
  without redesign or ADR ceremony.
- **Global-Optimum Gate (Options Comparison Required):** if the change touches
  a core business rule, shared interface/data contract, cross-module boundary,
  repeatedly patched hot spot, or triggers any decay signal above, pause before
  editing and compare at least two concrete options:
  - **Option A (Local Patch):** smallest immediate diff, plus what coupling,
    duplication, or decay it introduces or leaves behind.
  - **Option B (Global Optimum / Structural Consolidation):** how to unify
    authority, straighten dependency direction, or simplify the abstraction,
    plus its blast radius, migration cost, and reversibility.
- **Decision & Authority Rule:**
  - If **Option B** fits within the **current authorized scope and risk
    budget** and delivers lower long-term maintenance and defect cost, choose
    **Option B** rather than knowingly leaving architectural debt.
  - If **Option B** exceeds current authorization (for example, breaking public
    APIs, crossing into deferred stages, or rewriting out-of-scope modules),
    **do not perform an unauthorized rewrite and do not hide the decay**:
    deliver the currently authorized scope cleanly and record the observed
    decay evidence plus the Option B consolidation recommendation in an ADR or
    the Stop report for explicit follow-up authorization.

## 3. Cumulative Architecture Audit Across Iterations

Single-commit diffs can each look clean while cumulative iterations silently
degrade system structure. During multi-iteration work, Loop Review, or changes
to high-churn modules, Implementation Quality Review (and an Architecture
Reviewer when cross-module risk warrants per
[Project Engineering Context](project-engineering-context.md#reviewer-matrix))
SHOULD inspect cumulative evolution since the last stable baseline using
available host history (`git log`, module structure, and import/dependency
graphs):

- Check whether any of the five decay signals worsened across recent iterations.
- Cite concrete `file:line` references and dependency paths for every Finding.
- Protect external behavioral contracts with existing suites and targeted
  regression checks before and after any structural consolidation, while
  retaining security, data-integrity, compatibility, and accessibility controls
  per [architecture pattern selection](architecture-pattern-selection.md).

## 4. Human-Readable Architecture Decision Records (ADRs)

Architectural choices shape future iterations and human project direction.
Whenever a task crosses the **Global-Optimum Gate** (selecting a structural
direction, changing a core contract, consolidating cross-module decay, or
explicitly deferring an out-of-scope structural fix), automatically persist a
human-readable ADR.

### Where to Persist

1. **Reuse project convention first:** if the repository already has an ADR
   location (such as `docs/adr/`, `docs/decisions/`, or `adr/`), follow its
   directory, numbering, and structure.
2. **Default location when none exists:** create
   `docs/adr/ADR-NNN-<short-slug>.md` using the inactive template in
   [`.looppilot/ADR-TEMPLATE.md`](../.looppilot/ADR-TEMPLATE.md) (and maintain
   a compact `docs/adr/README.md` index once multiple ADRs exist). Keep project
   ADRs separate from task-local [`.looppilot/DECISIONS.md`](../.looppilot/DECISIONS.md),
   which is only for temporary shared-state continuity.
3. **Proportionality & write-scope boundary:**
   - Do **not** create ADRs for Fast-Path localized bug fixes, typos, formatting
     edits, or trivial non-structural changes.
   - Only write project ADR files within authorized repository edit scope. If
     scope or permissions block creating a docs file, include the concise
     human-readable ADR summary in the Stop report and disclose why it was not
     persisted.

### Human-Readability Standards

Write every ADR so a human owner or tech lead can understand the architectural
direction in under a minute without reading code diffs:

- **Plain-language Executive Summary first:** 2–3 direct sentences stating what
  was decided and why it matters to the project's direction.
- **Concrete evidence over jargon:** cite exact `file:line`, module boundaries,
  or observed decay signals rather than abstract buzzwords.
- **Side-by-side Options Table:** compare Option A (Local Patch) vs. Option B
  (Global Optimum) on architecture impact, decay risk, change cost, and
  reversibility so tradeoffs are transparent.
- **Explicit Deferred Consolidation:** when scope limits force a temporary
  local boundary, name the exact next-iteration structural fix so humans can
  prioritize it.
- **Traceable Supersession:** never silently delete or overwrite accepted
  architectural history; create a new ADR that supersedes the old one and cross-link
  both.
- **Public-safe & compact:** exclude private chain-of-thought, raw logs,
  credentials, or unverified claims.
