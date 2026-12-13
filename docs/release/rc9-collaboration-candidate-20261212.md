# RC9 Collaboration Candidate — 2026-12-12

Status: Partially Completed; NOT_RELEASE_READY.

## Scope and Boundary

The latest user goal is to continue RC9 and make checked collaboration with other
Skills the formal-version target. This work prepares a local compatibility and
documentation candidate. It adds no runtime, role, mode, Ledger, Barrier, or new
acceptance model.

Observed candidate branch: `codex/rc9-skill-collaboration`.
Observed starting HEAD: `9ec838c912ee23bed47f2a73cc845f0d35b08af1`.
The changed candidate is uncommitted. The original RC9 designation and frozen
product `811e724adbd39e2964242f682a9e41bc988f8b7d` retain their original meanings.
No installed Skill is promoted or synchronized by this work.

The sole parent Plan remains
`C:/Users/tutic/.codex/worktrees/rc5-native-verification/LoopPilot/.tmp/rc3-four-arms-20261122/rework-r1/PLAN.md`.
The old main checkout's unrelated RC4 edits are preserved.

## Deliverables

- [Core Skill](../../SKILL.md) routes composition to the
  [collaboration guidance](../skill-collaboration.md). A domain Skill keeps its
  method and applicable checks; LoopPilot governs execution, evidence, adaptation,
  and stopping in the same Goal and Plan.
- The managed manifest ships that reference. Its links are covered by the existing
  runtime-payload regression; acceptance material remains outside the payload.
- `COLLAB-001`, `COLLAB-002`, and `COLLAB-003` in `tests/scenarios.md` cover one-Plan
  delivery, required checks, scope and authority, unavailable Skills, and recovery.
  These are planned behavior scenarios, not observed passing runs.
- English and Chinese READMEs now identify RC9 and distinguish its frozen
  preparation from the changed collaboration candidate. The RC checklist retains
  its existing gates and records the latest formal-version goal.

## Observed Verification

Evidence root:
`C:/Users/tutic/.codex/visualizations/2026/12/12/01a268ba-2f96-79d0-a5ea-2abcb81c2b0f/rc9-collaboration`.
JSON receipts there record actual commands, exit codes, and log hashes. They are
maintenance records and grant no trust, signing, index, or release authority.

| Check | Current observed result | Evidence |
| --- | --- | --- |
| Public repository validator | exit 0 | `static.json`, `static.log` |
| Skill quick validation | exit 0 | `quick.json`, `quick.log` |
| Historical integrity | all 31 normalized and raw pins match; no extra files | `historical-audit.json` |
| Diff whitespace | exit 0 | `diff.json`, `diff.log` |
| Mermaid | 34 renders; all exit 0 and nonempty | `mermaid-renders.json` |
| Full repository regression | 1,423 tests, exit 0, no skips at the implementation/payload boundary | `full-suite.json`, `full-suite.log` |
| CI-required phase follow-ups | 72, 134, 89, and 3 tests; all exit 0, no skips | `followups-summary.json`, individual `test_*.json` receipts |
| Current payload native lifecycle | PowerShell 5.1/7 and Git Bash: 85 installed bytes match, CURRENT, C2_CLEAN; update/uninstall preserve user note | `native-archive-lifecycle.json`, `candidate-payload-r1.json` |
| Runtime-payload negative case | Omitting the collaboration document is rejected by the existing regression | `payload-negative.json` |
| Current runtime readback | 85 current source files still match the archive tested above | `current-payload-readback.json` |

The Python environment uses CPython 3.12 and the repository's pinned PyYAML 6.0.3.
Temporary fixtures stay outside the source. Windows PowerShell 5.1 and Git Bash are
required for the full-suite installation cases. The separate archive lifecycle
also selects PowerShell 7. Changed candidate bytes are pinned by the archive
digest; its publisher-declared marker names only the starting source baseline,
not a commit of this uncommitted candidate.

## Preserved Diagnostics

Initial environment setup was denied access to sandbox-created temporary files.
The first static check also caught an overlong core Skill and the checkout's
historical CRLF conversion. The entrypoint was shortened. Historical files were
restored only after their exact original Git bytes matched the existing raw pins
and their normalized content matched the checkout; no historical claim or hash
policy was changed. A full-suite attempt started on that invalid checkout was
explicitly interrupted and is not completion evidence.

The first local archive preparation lacked the mandatory `distribution/commit.txt`
input; all three installers rejected it before installation. New owned archive
and destination paths preserve that failure and separate the corrected run.
Install and update then succeeded; the checker's initial status command omitted
explicit archive mode and was rejected. Correcting that command continued only
the remaining status, byte, C2, and uninstall checks on the same owned installs.
These are maintenance infrastructure diagnostics, not product Finding closure
or formal behavioral retries. Earlier RC attempts and exhausted budgets remain
unchanged.

Normal Git status can list the restored historical files because its clean-filter
representation differs; their textual diff is empty and all 31 original raw pins
match. A later commit must preserve those bytes rather than stage normalization as
a historical change. This candidate has no commit authorization.

## Review and Remaining Required Evidence

The author checked the deliverable against the requested collaboration scope,
existing authority and verification rules, concise progressive disclosure, and
the observed maintenance evidence. This is a self-check, not independent Review.
Spec, Standards, Implementation Quality, and Verification & Evidence each still
require an owning independent decision before approval. No axis is marked N/A.

| Requirement | Status and reason | Residual uncertainty |
| --- | --- | --- |
| Real combined-task behavior | Required; the three new scenarios have not run in fresh observed host contexts | Selection, application of both methods, one Plan, authority and recovery behavior remain unverified |
| Independent four-axis Review | Required; no independent verdict is recorded for these changed bytes | Self-check and maintenance results do not establish approval |
| Exact changed-source native matrix and CI | Required for promotion/release; candidate has no commit, and this Windows host cannot observe the Ubuntu/macOS matrix | Local archive results cannot certify clean Git release installation or other platforms |
| Formal RC9 evidence, scores and approved index | Required; qualifying actual arms and current independent evidence chain remain incomplete | No Reference acceptance or existing gate closure follows from this candidate |
| Missing-Skill and conflict behavior | Required behavior evidence; planned cases are not executed traces | Static references cannot prove correct fallback or stopping |

No required check is waived. The existing 0–3 rubric, B7 format, eight acceptance
dimensions, original findings, FL-1R predecessor requirements, and RC gates stay
unchanged. Earlier frozen-source CI cannot verify this changed Skill or payload.

## Next Action and Stop Reason

Local implementation/payload maintenance checks are complete. Final source-only
report and Checkpoint records are checked separately by the public validator,
quick validation and diff check; they do not change the tested runtime payload.
Prepare independent review and real
`COLLAB-001` through `COLLAB-003` evidence for the exact changed combination. Keep
HanBBQ and original exhausted service records separate. Source commits, formal
launch budgets, signing/index actions, and release each need their own current
scope and authorization; this report supplies none.

The current recovery entry is [root CHECKPOINT.md](../../CHECKPOINT.md). Final
receipt pins are in `final-maintenance-evidence.json` under the evidence root.

Stop reason: the formal-version goal remains incomplete until real collaboration,
independent current-boundary review, and the existing RC acceptance requirements
are observed. This candidate does not declare release readiness.
