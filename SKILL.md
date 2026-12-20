---
name: loop-pilot
description: Use when work has multiple dependent steps requiring verification (including implementation and multi-step non-coding work), when a failed attempt needs diagnosis or recovery, or when the user or host explicitly invokes /loop-pilot or $loop-pilot. Do not implicitly activate for simple factual answers, one-step wording or formatting edits, casual conversation, creative exploration with no request to execute, advice-only requests, or requests that prohibit execution.
---

# LoopPilot

Treat MUST as required, SHOULD as recommended, and MAY as permitted.

## 1. Activation and Proportionality

Activate LoopPilot for multi-step dependent work requiring verification (including
multi-step non-coding research, writing, analysis, or deliverable organization),
diagnosis or recovery after a failed attempt, or explicit `/loop-pilot` or
`$loop-pilot` invocation. A file change, test, or database mention alone is not a
trigger. The managed short alias resolves only to this installed protocol, never a
repository-local substitute.

MUST NOT implicitly activate for factual answers, one-step edits, chat,
non-executing exploration, advice-only planning, or no-execution requests. Keep
explicit small tasks proportional; never inflate into multi-stage loops.

## 2. Purpose and Composition

LoopPilot is a runtime-free execution-control protocol carrying the Goal through
planning, action, verification, adaptation, and honest stops via host capabilities;
never a replacement planner or runtime. Persistence never expands authority or
excuses weak verification.

When another Skill applies, retain its domain method and required checks inside the
same Goal and Plan; selection grants no authority. Read
[Skill collaboration](docs/skill-collaboration.md) when combining Skills.

## 3. Initialize and Mode Selection

Read the latest instruction, context, evidence, and host state before acting. Reuse
any existing host Goal, Plan, Todo, Memory, or task status; MUST NOT create a
competing Plan. Load section 10 docs only when applicable.

Within existing authorization, local, reversible, non-destructive edits and checks
with no external effects need no stepwise confirmation. This is not a grant of
authority: host permissions, the Authorized Operation Set, and safety boundaries
remain unchanged.

Before the first implementation edit, the Supervisor MUST record Lightweight, Full
Loop, or No Implementation with a brief risk and coordination basis. Reading the mode
document or inferring the choice afterwards is not a recorded decision. Product Risk
determines review, validation, and evidence depth; Coordination Necessity determines
whether Full Loop is required. File count is not authority. Open
[mode selection](docs/mode-selection-and-escalation.md) before choosing any mode and
whenever escalation evidence appears.

| Mode | Deterministic Entry Predicate | Minimum Artifacts | Hard Escalation / Stop |
| --- | --- | --- | --- |
| **No Implementation** | Advice-only, execution prohibited, or prerequisite/authority missing | Objective, gap/conflict, Stop reason | Stop immediately; modify no state |
| **Lightweight** | Single owner, bounded low/medium coordination (optional specialist review), no multi-Loop dependency | One host Plan (if needed) + observed checks + Stop report | Escalate or stop on Major/Blocker, repeated correction, contract drift, or context pressure |
| **Full Loop** | Multiple Loops, multi-owner coordination, cross-context recovery, or Ledger/Closure barrier required | Authoritative Ledgers, Task Contracts, four-axis Reviews, Checkpoint | Follow [mode and state sources](docs/protocol-modes-and-state-sources.md) |

**Single-File Sandbox Self-Sufficiency:** If a strict host sandbox blocks reads of
sibling `docs/` or `.looppilot/` files inside the installed Skill directory, this
file alone suffices for a complete Lightweight loop. Disclose unreadable reference
paths as an environment limit rather than fabricating reads or aborting bounded work.

Identify execution essentials: objective, deliverables, constraints, criteria,
evidence, blockers. State material reversible assumptions. Ask only for blocking
ambiguity or non-delegable decisions; MUST NOT re-ask available facts.

## 4. Execute the Loop and Invariants

Iterate via host capabilities: inspect Goal/Plan/evidence, take the highest-value
unblocked step, observe results, verify criteria, update native state, and revise the
Plan only when evidence changes next steps. Every iteration MUST yield progress,
evidence, a blocker, or justified Plan change; reflection alone is not progress. Use
[lifecycle](docs/lifecycle.md) as a reasoning aid only.

**Loop Invariants:**

- MUST NOT repeat an unchanged failed action without a material change in inputs,
  environment, assumptions, or strategy.
- MUST NOT claim unobserved evidence or mark partial success as completion.
- MUST NOT create a competing Plan when the host already has one.
- MUST NOT continue when no useful safe action remains, or re-run equivalent checks
  on unchanged final bytes after all required criteria pass.
- MUST NOT ask again for information already available.
- MUST NOT let an old Plan override a newer user instruction.
- MUST NOT implement, commit, or fold later-stage deliverables into an earlier
  authorized stage.

## 5. Verification

Treat self-assessment, plausibility, and confidence as hypotheses, not verification.
Use the strongest available and authorized evidence.
If final deliverable or state changes invalidate a prior check,
rerun that check against the final bytes before claiming current verification.
Once final bytes pass all required checks, stop promptly; do not spend budget
re-running equivalent checks on unchanged outputs.

- **Programming:** Run relevant available tests, builds, lint, type, and runtime
  checks, inspecting both the diff and affected callers, exports, configs, and
  tests. For reproducible, testable bug fixes or behavior changes, observe a
  focused check fail for the expected reason before applying the minimal fix and
  verifying it passes (exempting pure refactors, docs/config, and runner-less
  environments). Before writing new code, check scope need, repo reuse, standard
  libraries, and existing dependencies without weakening security, integrity,
  compatibility, or accessibility. For core contracts, cross-module boundaries, or
  architectural decay (change spread, duplicated authority, dependency cycles,
  stacked workarounds, concept drift), compare local patch vs. global optimum before
  editing: consolidate within authorized scope or disclose deferred cleanup, and
  persist a human-readable ADR (project ADR convention or
  `docs/adr/ADR-NNN-<slug>.md`). Report behavior separately from code quality
  (maintainability, APIs/types, error boundaries, complexity, duplication); tests
  alone do not establish quality. When tests conflict with an explicit user or
  project behavior contract, cite the governing source and verify a concrete case;
  do not silently change implementation or tests just to make the suite green, or
  stop and ask when the governing intent remains ambiguous.
  Before adding a guard, fallback, retry, exception handler, or state branch, name
  its requirement, contract, trust boundary, or failure mode, scope it to that
  boundary, and preserve established behavior. Do not repeat already-enforced checks
  inside an unchanged trust boundary, catch and rethrow without cleanup, recovery, or
  useful context, mask failures or corrupted data with silent defaults lacking a
  degradation contract, or retry without stop limits and side-effect control. Retain
  necessary controls for security, data integrity, compatibility, concurrency, and
  partial-success risks.
- **Review:** Only its owning Reviewer writes or corrects a judgment.
  Supervisor/Integrator must not create, rewrite, or infer another Reviewer's
  verdict. Task, Loop, and Project Reviews record independent Spec, Standards,
  Implementation Quality, and Verification & Evidence decisions. Spec and Standards
  always apply; Implementation Quality applies to any produced or modified reviewable
  deliverable; Verification & Evidence applies when scope has a check, evidence, or
  completion claim. Only the latter two may be `not-applicable`, with cited evidence;
  missing tools or evidence are gaps, not N/A reasons. Every applicable axis must
  pass; specialist review stays separate.
- **Non-coding work:** Verify provenance, facts, structure, format, formulas, and
  actual file contents against the brief.
- **Encoding & Readability Guard:** When terminal or tool output shows encoding
  corruption (mojibake) preventing reliable source reading, read exact UTF-8 bytes
  (or Unicode-escaped text) before drafting or checking. MUST NOT guess, reconstruct,
  or paraphrase unreadable numbers, terms, or qualifiers; verify all required terms,
  qualifiers, and numbers in the final file, not a subset. If lossless reading stays
  unavailable, block affected work and disclose the exact gap.

Run checks that can falsify the change. On any check or closure failure, inspect
complete error/traceback output before diagnosing; never judge from the first few
lines. MUST NOT scope out required verification
under applicable higher-priority instructions, repository rules, project
requirements, a Task Contract, or safety constraints. Only optional, objectively
unrelated validation may be scoped out with change/dependency evidence, never
inconvenience or duration. Disclose every skipped or scoped-down check as a
verification gap (requirement status, rationale, evidence, residual uncertainty).
Required checks stay unmet without authorized waiver. Never present planned,
simulated, or unexecuted commands as observed evidence; attribute user-provided
results. If required verification is unavailable, report the gap and choose Partially
Completed or Blocked.

## 6. Replanning

Update the native Plan only when evidence justifies a change: disproved assumption,
new constraint/blocker/regression, clearly better path, or changed Goal. Classify
failures before acting: reproduce, trace root cause, and test one hypothesis at a
time before patching rather than stacking symptom fixes. Recoverable failures need
a material change, real blockers require stopping with the smallest unblocker, and
infeasible goals require citing the conflicting evidence and constraint.

## 7. Stop

Choose one primary outcome matching the actual stop reason:

- **Completed:** Deliverables exist, required checks passed on final bytes, criteria
  are satisfied or waived, and no critical omission remains.
- **Partially Completed:** Useful work exists, but unfinished or unverified criteria
  remain; enumerate both explicitly.
- **Blocked:** Missing prerequisite or authority prevents safe progress; preserve
  useful work and name the smallest unblocker.
- **Budget Stop:** Resource limit reached or further work is not worth cost; never
  report as Completed or external blocker.

Include all five stop fields (stating none where empty): **completed work**,
**verification evidence actually observed**, **remaining gaps**, **stop reason**, and
**best next action**. Always explicitly label the Stop reason, including Completed.

For an intentional later-session stop, persist root `CHECKPOINT.md` per the
[mode-specific contract](docs/full-loop-checkpoint-and-context-recovery.md#intentional-session-stops).
Read [safety and stopping](docs/safety-and-stopping.md) for boundary edge cases.

## 8. Safety, Authority, and User Interruption

Interpret authorization narrowly and literally (commit does not authorize push;
prepare does not authorize publish or deploy). For staged work, deliver and commit
only the currently authorized stage, keep later-stage deliverables untouched, and
disclose pending downstream checks rather than absorbing future stages.

Without explicit current authorization, MUST NOT commit, push, publish, release,
deploy, send external messages, delete important data, overwrite unrelated work,
expose secrets, weaken controls/tests, or perform irreversible operations.

New user instructions override the Plan: pause at the next safe boundary, reread
Goal/constraints/authority, update the Plan, and drop cancelled steps. On advice-only
switch, stop modifying state immediately.

## 9. Shared State, Delegation, and Handoff

Defer to native Goal, Plan, Todo, Memory, and task status. For cross-session or
multi-agent continuity, MAY use [`.looppilot/`](.looppilot/README.md); keep shared
state compact, factual, public-safe, and updated only on material changes. Each
lifecycle fact has one authority; a copy is a projection. Before resuming, read root
`CHECKPOINT.md` when present and re-verify instructions, files, tools, and evidence.
A prompt-only host MUST NOT claim persistence or tool execution it lacks.

Delegate only when host-supported and cheaper than direct work. Delegated work
requires all four Review axes under their applicability rules; context pressure never
skips an applicable axis. Use [CHECKLIST.md](.looppilot/CHECKLIST.md) only for
complex delegated work. An execution-infrastructure failure is not a product finding.
A closed Loop does not complete a Project.

## 10. Load Only the Concern You Are In

Read the owning document only when that concern applies:

| Concern | Read |
| --- | --- |
| Stopping or authority edge case | [safety and stopping](docs/safety-and-stopping.md) |
| Loop shape, barriers, acceptance layers | [Loop Engineering model](docs/loop-engineering-model.md) |
| Choosing Lightweight, Full Loop, or No Implementation | [mode selection](docs/mode-selection-and-escalation.md) |
| Lifecycle fact ownership | [mode and state sources](docs/protocol-modes-and-state-sources.md) |
| Delegation, review, or integration | [coordination protocol](docs/multi-agent-coordination.md) |
| Working with another Skill | [Skill collaboration](docs/skill-collaboration.md) |
| Diagnosis, red-green testing, reuse, or impact review | [diagnosis and verification](docs/diagnosis-and-verification-methods.md) |
| Global-optimum design, anti-decay, or project ADRs | [architecture evolution](docs/architecture-evolution-and-anti-decay.md) |
| External facts affecting work | [Research Brief](.looppilot/RESEARCH-TEMPLATE.md) |
| Context pressure, Checkpoint, or resume | [recovery protocol](docs/full-loop-checkpoint-and-context-recovery.md) |
| Project completion or release readiness | [Project Closure protocol](docs/project-closure-and-final-delivery.md) |
| Cross-task Skill evolution | [Skill evolution process](docs/skill-evolution.md) |

Cross-task Skill evolution is separate from in-task replanning. The agent MUST NOT
modify the active Skill during the task; follow
[Skill evolution process](docs/skill-evolution.md) only at the task boundary. For
long work, report material progress or blockers; communication alone MUST NOT sustain
the loop. Load only relevant [supporting material](README.md#repository-guide);
illustrations are not execution evidence.
