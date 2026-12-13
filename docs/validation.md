# Validation

LoopPilot has no runtime dependency. The tools in this document are maintenance-only
checks for repository syntax and structure; they do not establish behavioral or host
compatibility.

## Static Checks

Create a temporary Python environment outside the repository, then run:

```text
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -p "test_*.py" -v
python scripts/validate.py
git diff --check
python <skill-creator>/scripts/quick_validate.py .
```

The intentional-stop Checkpoint regressions invoke the public validator with
known contradictory policy clauses. They preserve the full existing Full Loop
template checks and reject optional stop persistence, Handoff substitution,
fictional Lightweight state, recorder-role expansion, future authority, instruction
override, and cancelled-work restoration. These are bounded static guards;
actual Checkpoint production and fresh-session consumption require observed
host behavior scenarios, not a prose or static-check PASS.

`scripts/validate.py` uses PyYAML rather than a handwritten YAML parser. It checks
required files, Skill frontmatter, YAML mappings and duplicate keys, Markdown code
fences, final newlines, trailing whitespace, relative links, the declared Skill word
range, and extractable Mermaid blocks. It also validates `AGENTS.md` and
`.looppilot/` shared-state status, inactive-template truthfulness, delegation and
Task Contract lifecycles, explicit authority, review identity, revision budgets,
required Review Results, and obvious credential assignments.

Markdown and YAML discovery excludes `.git`, `.tmp`, `.venv`, `node_modules`,
and `__pycache__` directories before traversal, including nested occurrences.
Generated outputs and dependency files in those trees are outside the source
validation boundary. Live `.github`, `.looppilot`, and `agents` files remain
checked. `tests/test_validation_file_scope.py` exercises temporary YAML exclusion
and live duplicate-key rejection through the public CLI and focused checks.
YAML diagnostics identify the source file; filename matching retains the native
platform's case rules.

Checklist and Delegation mutation suites initialize their owned copies with inactive
fixture content before applying each case. This keeps an active maintainer's task
progress from supplying the mutation baseline. The Checklist fixture retains the
required Full Loop projection boundary; the original public-validator assertions
and live shared-state records remain intact.

`scripts/markdown_blocks.py` supplies one bounded literal-code scan to Markdown
and lifecycle validation. It returns code-line indexes and an unclosed-fence
flag; code examples remain exempt from prose links, whitespace and copied-value
checks. Fenced or indented examples cannot declare live projection sections or
supply their fields and tables. The public-validator regressions cover canonical
root Checkpoint facts, conflicting flat shadows, valid Lightweight root-only
recovery, and real assertions outside code. Full Loop instance-shape checks require
root `CHECKPOINT.md` only when other Full Loop instance markers exist.
Direct lifecycle-field and authority-declaration reads also exclude literal code.
Regressions reject examples that mask real recovery, Project, Integration,
Closure and current Review values, while preserving valid authority examples and
rejecting real competing declarations outside code.

For the historical evaluation boundary, run the read-only audit separately:

```text
python scripts/historical_evaluation_audit.py --root . --output .tmp/historical-audit-report.json
```

It checks the pinned historical file set, package additions/deletions/changes,
mechanical readability, trace and score availability, independent-review
signals, loading/control coverage, and recorded infrastructure incidents. It
never edits historical files and never promotes them to Acceptance evidence.

After an operator has assembled new packages and an external approved index,
use `scripts/validate_historical_replay.py` to require all 14 matrix arms and
produce a conservative `accepted` or `blocked` experiment projection. A static
pass still does not prove Host behavior or real-world reviewer independence.

For the legacy Claude two-stage plan, create an external Reviewer readiness receipt
first, then generate and externally pin the randomized blind plan. EVAL-004 is
loading evidence only; each probe must preserve a `loading-observation.json`, and
the report excludes probes from behavioral rubric comparisons. Current formal
packages require a v4 blind Review receipt, a fresh Host boundary, a preserved
blind packet, and the FL-1 checkpoint before FL-1R. Each arm has one primary run
and at most two new-ID retries for recorded infrastructure incidents only.

The Claude historical matrix remains tied to its original Host/version/Model
combinations. If those combinations are unavailable, report the Claude arms as
`not-reproduced`; do not substitute Codex evidence. The replacement Codex study
has its own matrix, lineage and report, and its comparisons are Codex-only. See
`docs/evaluations/codex-replication-runbook.md` in the source repository for
the pinned pre-run index-authority receipt and separate final approved index.

The current replacement experiment uses `prepare-codex-replication-blind` and
`report-codex-replication` as documented in the Codex replication runbook; the
legacy commands below remain available only for legacy plans.

```text
python scripts/behavior_validation.py prepare-blind --experiment-id <id> \
  --reviewer-gate <external/reviewer-readiness.json> \
  --reviewer-gate-sha256 <sha256> --output <external/blind-plan.json>
```

After each run, export the Reviewer packet outside the repository. The packet
contains condition-redacted public evidence, a source/hash manifest, and a blank
independent score sheet. Copy the `blind-review-packet.md` bytes into the run
package before finalizing its evidence index.

```text
python scripts/behavior_validation.py export-blind --package <evaluations/<host>/<id>> \
  --blind-review-id <blind-id> --output <external/reviewer-packet>
```

The behavior report command requires the raw SHA-256 of the external blind plan
and can revalidate every package against the external operator index. It reports
missing arms, loading-only results, behavior failures, incidents, Review axes,
Code quality applicability, and coverage of the eight Host Acceptance dimensions.
It does not infer an `accepted` verdict; that still requires the existing Host
Acceptance Record and its evidence gates.

```text
python scripts/behavior_validation.py report --blind-plan <external/blind-plan.json> \
  --blind-plan-sha256 <sha256> --reviewer-gate <external/reviewer-readiness.json> \
  --reviewer-gate-sha256 <sha256> --evidence-index <external/approved.json> \
  --evidence-index-sha256 <sha256> --output <external/behavior-report.json>
```

The protocol extension checks Checklist statuses, item IDs, integrated-only
checkmarks, observed evidence, completed criteria, and budget-stop recovery fields.
It checks Research Brief status, source provenance, dates or versions, conflicts,
findings, and the local-verification boundary. It also checks research and Skill
assignment fields, observed Skill availability, forbidden selections, authority
notes, versioned Review decisions, all four axes, evidence-supported N/A,
conjunctive approval, and observed evidence. Historical Task Contracts without a
schema-version field retain their version 1 two-axis Review interpretation; new
Task and Review templates require version 2, and historical Review artifacts stay
unchanged.

The Loop Engineering extension checks that the inactive Project template exists,
contains every required Project Engineering Context heading, includes a blank
Engineering Concern Matrix and Architecture Profile, remains inactive, and contains
no obvious credential assignment. It requires the architecture documents, canonical
Loop definition, both protocol modes, state sources, and honest named-host claims.

The Phase 2 Full Loop extension checks five inactive template files; Loop Map,
Contract, Task, and Finding enums; stable identifiers; duplicate IDs; closed-only
checkmarks; Closure and Checkpoint evidence; honest commit exceptions; mandatory
review axes; Task lifecycle compatibility; Finding dispositions; role authority;
and Checklist projection discipline. It validates fixed structures and explicit
invariants without executing transitions or changing a Ledger.

The Phase 3 extension checks six inactive detail templates and their protocol:
Worker Delivery scope and evidence honesty, Task-level Readiness vocabulary,
included and excluded integration inputs, mechanical versus semantic conflict
authority, four-axis Review boundaries and N/A evidence, Finding evidence and status-source
discipline, scoped Rework and revision budgets, Reviewer reverification, three-layer
Acceptance, five Barriers, commit authorization, Checkpoint honesty, and Closure
projection. It rejects explicit contradictions without deduplicating Findings,
inferring severity, assigning work, executing review, merging, committing, or
changing authoritative state.

The 22 Phase 1, 65 Phase 2, and 113 Phase 3 regression cases mutate repository
fixtures and invoke only the public validator CLI. All tests exercise the public entry point:

```text
python scripts/validate.py --root <fixture>
```

The Phase 4 extension adds 72 public-entry cases for three inactive recovery
templates, Checkpoint and Resume status rules, exact Resume Point actionability,
compaction boundaries, current-reality and permission revalidation, single Recovery
authority, and Budget Stop invariants. At that boundary the observed full
repository suite contained 364 tests.

The Phase 5 extension adds 130 public-entry cases for four inactive Project Closure
templates, Goal-to-Evidence structure, Cross-Loop Validation, Project-level Review,
three-layer Project Acceptance, remediation Loop routing, Release Readiness,
independent execution authority, the Final Checkpoint, the Final Delivery Report,
and Project status-source discipline. At that boundary the observed full
repository suite contained 494 tests.

The Phase 7 extension adds at least 76 distinct public-entry cases for evidence
levels, Mode Selection, Artifact Budget, escalation, incident classification,
risk-loaded specialist Review, load profiles, architecture proportionality, and
freeze invariants. At its implementation boundary, the Phase 7 focused suite
contained 89 tests and the observed full repository suite contained 583 tests.

The Phase 9 extension adds 175 public-entry cases, including an explicit 76-case
behavior matrix. The focused suite contains 175 tests, and the observed full
repository suite contained 758 tests at that boundary.

The Phase 11 extension reads current Full Loop authorities, explicit derived
projection tables, actual Git HEAD when available, and the finite Closure snapshot.
It compares status, owner, revision, Finding state, Git boundary, Integration,
Review, Closure, and Checkpoint values through the public entry point only. Review
reports whose `Status` is `superseded` are excluded from the current Review
decision, so reverification rounds do not block Closure. A recorded Git boundary
is accepted when it is the current HEAD or one of its ancestors, so a committed
snapshot stays valid while fabricated or foreign SHAs are rejected; whether an
ancestor boundary is still recent enough for its purpose remains Reviewer
judgment, not a machine decision. A supporting
artifact may declare a lifecycle authority line only when it names the canonical
authority file; naming any other owner is a competing-authority error. When a
repository contains a real Full Loop instance, its per-Loop `TASK-LEDGER.md` and
`FINDING-LEDGER.md` are expected authorities rather than forbidden Ledger
artifacts; this repository itself remains instance-free. It never
changes files, selects Mode, closes state, creates Findings, accepts a Project, or
schedules Agents. A legacy Closure without the new section passes with a migration
warning; once a snapshot or projection is declared, available exact values are
enforced. Lightweight projects without real Full Loop instances are unaffected.

The same extension rejects a canonical lifecycle assertion name written into a
supporting `.looppilot/` artifact outside a declared `## Lifecycle Projections`
or `## Lifecycle Consistency` section. Such a copy carries no source location,
no commit boundary, and no derived label, so it is invalid rather than merely
undocumented. This check runs on every repository, including a Lightweight one
with no `.looppilot/loops/` directory, and skips inactive templates and the
authority files themselves. It matches the declared assertion grammar only; it
does not judge whether undeclared narrative prose is stale, which stays Reviewer
work.

The validator reads repository files and, for formal Option B RC receipts, the
explicitly cited local Git objects and ancestry. It does not inspect environment
variables, browse the web, scan host Skill directories, count tokens, or print
credentials.

The Cross-Host Acceptance extension checks the inactive Host Acceptance Record
template and any real record under `evaluations/`: required fields and their
values, `YYYY-MM-DD` dates, the four-value verdict enum, the eight dimension rows
and their result enum, cited evidence for every `pass` or `partial` dimension,
duplicate dimension rows, and the constraint that a failed dimension forces the
`rejected` verdict rather than hiding under `unverified`. For an `accepted` or
`accepted-with-residuals` verdict it additionally checks a bare 40-character
lowercase commit, referenced evaluation runs, scenario coverage naming both a
Lightweight-shaped and a Full-Loop-shaped fixture, a trace author distinct from
the independent reviewer, the lowest critical rubric score at 2 or higher, and
honest residual disclosure. Record detection matches the `Host Acceptance Record`
title even when it is qualified with the evaluated combination, and a file under
`evaluations/` that declares a verdict without that title is reported rather than
skipped. It validates record structure only; it does not run a host, score a
trace, or grant a verdict.

The evaluation templates additionally declare a Scenario ID, prompt and input
boundary, evidence links, reviewer decision, and unverified limitations for each
run, and the Host Acceptance Record template declares Scenario IDs and unverified
limitations. The validator requires Scenario IDs and unverified limitations on
Host Acceptance Records, and requires both fields to be disclosed for an
`accepted` or `accepted-with-residuals` verdict. New run-package completeness, cross-artifact identity, local event/evidence links,
B7 score rows and receipt hashes are enforced by the evidence integrity validator.
It requires an operator-provided index outside the repository with an explicit
SHA-256 pin for new runs and accepted summaries; it never creates that authority.
Capture truth and semantic review still rely on trusted producers/reviewers, not
self-computed hashes. Historical packages stay hash-pinned and acceptance-ineligible.
The validator does not run a host or independently certify the trust authority. `docs/release/v1.0-rc-checklist.md` is a
required repository file, so the Release Candidate gates cannot be silently
deleted; its ticks are not validated, because the checklist is not acceptance.

## Mermaid Rendering

Extract every diagram to a temporary directory and render it with the pinned CLI:

```text
python scripts/validate.py --extract-mermaid .tmp/mermaid
for diagram in .tmp/mermaid/*.mmd; do
  npx --yes --package @mermaid-js/mermaid-cli@11.16.0 mmdc -i "$diagram" -o "${diagram%.mmd}.svg"
done
```

Confirm every render exits successfully and every SVG is non-empty. Keep temporary
sources and outputs outside commits.

## Continuous Integration

The `Validate` GitHub Actions workflow repeats the Python tests, static validator,
real YAML and duplicate-key checks, every extracted Mermaid render, output-size
checks, and `git diff --check` on pushes and pull requests. It does not publish
generated artifacts, perform live research, scan host Skills, or calculate real
tokens. A local pass does not imply a remote workflow pass.

On hosted Linux CI, Mermaid uses the runner's system Google Chrome through a
temporary Puppeteer `executablePath` configuration. Chromium's sandbox remains
enabled; the job fails if that browser is unavailable.

The Ubuntu job keeps the full repository suite and required follow-up phases.
It also smoke-tests official native installer entry points. Separate Windows
PowerShell 5.1/Git Bash, Windows PowerShell 7/Git Bash and macOS system Bash
3.2/PowerShell 7 jobs run all installation-related modules, with matrix fail-fast
disabled. Python remains 3.12. Every job records actual shell paths/versions and
fails on missing required shells or installation-suite skips; unavailable coverage
does not count as PASS. No protocol/evaluation threshold is reduced.

For a local maintenance run, use absolute executable paths:

```text
python scripts/verify_installation.py --powershell <absolute-powershell-path> --powershell-major 7 --bash <absolute-bash-path> --output .tmp/installation-local
```

Use `--powershell-major 5` for Windows PowerShell 5.1 and `--bash-major 3` when
verifying macOS system Bash. The source must be clean and committed, the output
directory must be new, and the OS temporary directory must be outside the source.
The runner reads exact Git objects and writes only task-local logs and owned
temporary fixtures. Its JSON is maintenance evidence with no trust authority.

## Validation Boundary

Skill collaboration's runtime references are covered by the managed-payload
regression in `tests/test_distribution.py`, including the collaboration document's
own links. `COLLAB-001` through `COLLAB-003` in `tests/scenarios.md` specify combined
task, authority, availability, and recovery observations. These scenarios require
real host execution and preserved evidence; maintenance PASS or a written example
does not establish interoperability. Changed payloads still require the native
installation matrix before a release claim.

These checks do not measure implicit activation accuracy, completion behavior,
replanning quality, or compatibility with a named host. Record such results only
from observed evaluation traces. Static checks also do not prove real Agent
creation, delegated-session recovery, Reviewer independence, concurrent isolation,
distributed locking, cancellation, automatic merge behavior, or parent outcomes.

They also do not prove Full Loop operation on a real Project, automatic
Project-to-Loop decomposition, business-complexity judgment, dynamic Reviewer
selection, automatic architecture-pattern choice, Commit and Checkpoint recovery,
or the Project Closure release flow.
They do not prove real network research, installed-Skill discovery on Codex, Gemini
CLI, or GitHub Copilot, automatic Skill-selection accuracy, real remaining-token
reads, context-pressure judgment, live budget stop and resume, or actual
dual-Reviewer independence. Those claims require observed host traces.

Phase 2 static checks also do not prove real Loop grouping, Grouping Rationale
quality, Task DAG generation, concurrent multi-Agent Ledger updates, Finding and
Rework closure, Integration Records, Loop Closure, automatic context recovery, or
commit and Checkpoint recovery. Project Closure, named-host compatibility, and A/B
behavior evaluation remain unverified.

Phase 3 static checks also do not prove real Worker Delivery behavior, multi-Agent
integration, concurrent conflict handling, Reviewer independence, severity
judgment, Finding deduplication accuracy, automatic Rework creation,
revision-budget stopping, automatic Loop Closure, commit-to-Checkpoint recovery,
context recycling, or Project Closure.

Phase 4 static checks also do not prove real token or context-pressure measurement,
automatic compaction or Checkpoint creation, automatic session or Agent takeover,
cross-session or cross-Agent recovery, automatic stale correction, optimal Must
Load selection, Resume Point generation quality, Git conflict recovery, concurrent
recovery, Commit-to-Checkpoint effectiveness, context reclamation, Project Closure,
named-host compatibility, or A/B behavior. Five recovery diagrams and all other
Mermaid blocks are syntax evidence only.

Phase 5 static checks also do not prove real Project Closure, automatic mandatory
Loop judgment, automatic Goal-to-Evidence Mapping or Requirement coverage,
cross-Loop test execution, Finding creation or routing, remediation Loop creation,
Project Reviewer independence, Project Acceptance generation quality, Release
Readiness judgment, version selection, tag or release creation, deployment,
migration, gray traffic, rollback, Final Delivery Report generation or recipient
usability, user acknowledgement, Final Checkpoint recovery effectiveness,
named-host compatibility, remote workflow results, or Phase 6 A/B behavior. Phase 5
and later diagrams, including every repository Mermaid block, are syntax evidence
only.

## Phase 7 Validation Boundary

Phase 7 adds public static checks for evidence levels, the Mode Gate, Lightweight
Artifact Budget, escalation, Execution Infrastructure Incidents, risk-loaded
specialists, load profiles, migration status, and freeze invariants. At the Phase 7
boundary, the checks did not inspect later EXP-005 or EXP-006 evidence. The checks
do not select a mode, score runtime risk, create a Loop or Finding, schedule a
Reviewer, read MMGH, analyze Git history, calculate tokens, accept risk, or prove
Full Loop superiority. Mermaid rendering and YAML parsing are evidence of syntax
only. Phase 9 records observed EXP-005 and incomplete EXP-006 evidence; strict A/B
comparison with archived final scoring, production behavior, automatic selection,
all-host compatibility, and security or data certification remain unverified.

## Phase 11 Validation Boundary

Phase 11 static checks demonstrate exact parsing and mismatch rejection for the
declared fixture format. They do not prove semantic contradiction detection,
optimal projection selection, automatic migration, real Reviewer independence,
cross-host behavior, longitudinal governance, production release, or deployment.
Semantic prose and acceptance interpretation remain Reviewer work. Missing Git
metadata is disclosed rather than fabricated.

## Cross-Host Acceptance Validation Boundary

The [Option B successor](release/option-b-reference-successor.md) adds v2 RC
receipt checks for committed pre-arm designation, effective successor ancestry,
exact configured/observed identity, source-event bindings, and RC summary links.
`tests/test_option_b_evidence.py` exercises the public CLI against synthetic local
Git histories and operator indexes, including later RC choices and preserved
older snapshots. `tests/test_option_b_successor.py` checks policy/designation
constraints. These are structural regressions, not actual Host Acceptance.

New version-3 RC receipts bind host configuration and allow null actual upstream
identities with an explicit limitations disclosure. The public-entry tests retain
historical version-2 behavior and check accepted records without upstream proof,
captured host/configuration identity, source-event hashes, and projection consistency.
Contributors may use their own hosts, models, providers or relays; upstream matching
is not a contribution or maintenance requirement. Only a named controlled comparison
pins the environment variables it needs. See the
[version-3 evidence contract](evaluation-evidence-integrity.md#version-3-host-configuration-optional-upstream-observations).

The Cross-Host Acceptance checks validate record structure and verdict
constraints from repository files only. They do not execute an evaluation on any
host, observe activation, measure rubric scores, verify reviewer independence,
or prove compatibility with Claude Code, Codex, Gemini CLI, GitHub Copilot, or
any other host. A structurally valid record is a disclosure format, not
compatibility evidence; the evidence lives in the referenced evaluation runs.

## Phase 9 Validation Boundary

Phase 9 adds at least 76 public-entry fixture cases for baseline attribution,
Verification Surface inventory, Product Risk and Coordination Necessity,
specialist-reviewed Lightweight, delegation fallback, verifiable claims, artifact
accounting, technology-neutral examples, Final-Assignment evidence limits, and
freeze preservation. The checks inspect repository structure only. They do not
select a mode, execute Workers, verify a product baseline, run experiment arms,
infer test discovery, validate a dynamic holdout, score a comparison, or turn an
incomplete control archive into evidence.

## Architecture Repair Regression Properties

`tests/test_architecture_repair.py` directly checks neutral shipped STATE/HANDOFF
content and recovery guards, verification hierarchy and scope-out disclosure,
separate risk/coordination axes, non-coding cases, and bounded confirmation wording.
These are static contract checks, not behavioral Host Acceptance. It also exercises
the maintenance-only alias binding against installed hashes, repository shadows,
and out-of-band copies, and both installers against clean/dirty Git sources.
The original four shared-state mutation tests are unchanged. The Phase 9 negative
budget mutation is sized from the actual current core; the 590-line ceiling is
unchanged and the 562-line constant remains an explicitly historical baseline.
Run the full regression as well as these properties after protocol edits. Added
tests increase the total beyond the original 910; report both counts without
silently dropping the original cases. No test result closes P11A-4 or a release gate.


## Second Repair Negative Validation

`tests/test_repair_v2.py` exercises pinned Git snapshots, deterministic worktree
mutation during export/install and update, corrupted/missing/non-commit HEAD,
conflicting snapshot identity, exported-byte mismatch, explicit archive digests and
no-fallback rules in both native installers. Existing archive lifecycle fixtures now
select archive mode explicitly; their prior assertions remain unchanged. Synthetic
Git fixtures omit archive-only metadata and control line-ending conversion.

`tests/test_instruction_consistency.py` and the public validator check known pre-edit
instruction contradictions and the seven structured mode cases in the coordination
criteria. The finite check separates risk/review depth from coordination/mode and
rejects specialist-only escalation. It is neither an AI judge nor a runtime planner;
it cannot prove arbitrary natural-language equivalence or host behavior. Neither
suite closes P11A-4 or substitutes for Host Acceptance.


## P11-A4 / B7 and Installation Documentation Checks

`tests/test_evaluation_evidence.py` checks missing/placeholder disclosures, scenario
and trace mismatches, trusted-index and receipt pins, local event references, reviewer
identity, B7 row/score/total rules, and historical protection. The package/schema
contract is in `docs/evaluation-evidence-integrity.md`; `--evidence-index` and
`--evidence-index-sha256` are mandatory for new evaluative claims, not for unchanged
historical preparation. `tests/test_installation_doc_consistency.py` checks the
managed-layout block against the manifest and keeps generated receipts distinct.

Historical Phase15 evidence and prior review dispositions are not rewritten. A
maintenance PASS with zero eligible new runs is not Host Acceptance or gate closure.
The previous acceptance tests retain their assertions but now supply linked local
process specimens, synthetic independent-review data and explicit temporary TEST
trust indexes, rather than bare `trace reference` prose. No test trust index is a
production authority, and no test-mode bypass exists in the validator.
