# RC4 Record Maintenance Validation — 2026-12-04

Evidence level: maintenance verification. These checks validate repository source,
records and preservation; they do not accept a formal behavior run or a Host.

## Complete observed check boundary

The task-owned source snapshot retains all 312 tracked/current-record files,
byte-for-byte, plus actual Git history and HEAD
a7b7967b1cec453c50a9f4f4ee5a62c1b635ceae. Product remains
35c367b8b4a2a144b19b21457f7182554f901592 / cc041f06a2f7a7e77c61487c922e3a2681596346.
Only unregistered transient directories/logs were excluded from the clean copy;
no original test, assertion, source or current explicit record was dropped.
Snapshot manifest: `.tmp/rc4-refresh-20261202/resume-validation-source-r2-manifest.json`.

| Required maintenance check | Observed result |
| --- | --- |
| Full `unittest discover -s tests -p "test_*.py" -v` | Exit 0; 1,355 tests; zero skips; final OK |
| Public static validator | Exit 0 on the complete source snapshot |
| Skill quick validator | Exit 0; Skill valid |
| Historical preservation audit | Exit 0; historical evidence remains ineligible |
| Current-root `git diff --check` | Exit 0 |
| Post-test source drift | No snapshot-file drift |

The exact argv, working directories, actual times and stdout/stderr SHA-256 pins
are in `.tmp/rc4-refresh-20261202/resume-clean-r2-verification-receipt.json`.
Python is CPython 3.13.13 on Windows. This local maintenance result does not imply
a new Linux/macOS, Python 3.12, remote CI or live-host result.

The working source later advances only current Checklist/Delegation/Checkpoint
and result-disclosure metadata. Current-root static/quick/history/diff results,
the exact current record manifest, protected-source comparison and any differences
from the tested snapshot are recorded separately in
`.tmp/rc4-refresh-20261202/resume-final-root-r4-receipt.json`.
Those current-root checks must pass before final record integration; a copied
snapshot's pass is not silently presented as testing later record text.

## Preserved failed and interrupted checks

- Initial shared-record static log reports 16 missing shape/field errors after
  records were compressed. The fixed headings/fields and projection boundary
  were restored under the unchanged validator; `resume-static-r2.log` and its
  observed tool exit 0 establish the repair. The initial command's numeric exit
  receipt was not recovered; its error diagnostics are preserved and no initial
  passing result is claimed.
- Initial sandbox full discovery exited 1: 1,283 tests and 1,599 errors, including
  default Windows temporary-directory access/import failures. Complete original
  stdout/stderr and `resume-full-receipt.json` are preserved. It is not a product
  failure claim or counted as a successful regression run.
- An elevated live-root retry produced no test output and was stopped by the
  Supervisor; the tool reported exit 1. No final unittest or shell completion
  receipt exists for it. Both empty original logs remain; no pass is inferred.
- A first clean-copy Git clone was rejected by sandbox Windows signal-pipe
  permission. Its authorized retry succeeded before testing; snapshot construction
  retained every current source/test record and actual history. No network fetch
  or source commit was performed.
- The first complete clean-source run executed all 1,355 tests with zero skips
  but failed 24 assertions. The changed Checklist title broke one source marker,
  and its empty Lifecycle Projections declaration broke Full Loop fixture
  consistency. Both were introduced record regressions. Parent restored the
  original title and moved the no-projection disclosure to Full Loop Relationship;
  no test, assertion, validator, role boundary or threshold changed. All 22 unique
  methods covering those 24 failure results then passed. A new complete r2 suite
  supplies the successful result above. Original source, full logs and
  `resume-clean-verification-receipt.json` remain unchanged; full stderr SHA-256
  is 78f3248d2b3ee723ed77cba7ddf860e1a40960567d5cf1fa433438d7f2393c7d.
- TASK-059's original whole-record Review is revision-requested at that failed
  boundary. It is preserved unchanged. Any later approval belongs to the
  separately versioned TASK-059-r1 Review, after full required reverification.

Temporary-access/clone failures and the interrupted live attempt are execution
infrastructure incidents. The shared-record shape errors and 24 failures are
introduced record regressions, corrected within record scope. Neither category
changes frozen evidence, original formal reviews, thresholds or authority.

The first current-root check receipt recorded four unchanged Markdown files as
diagram changes because its ad hoc scope guard compared raw Git LF bytes to
existing CRLF worktree bytes. All four required checks had exit 0. The diagnostic
`mermaid-scope-diagnostic.json` observes LF-normalized equality for those files
and an empty tracked Git diff. The r2 scope check uses text normalization only
for this diagram-change decision; all source, capture, Review and record byte
pins remain strict. The original root receipt and its logs are preserved, and
the new current-root result uses separately named r2 receipts/logs.

## Scoped checks and remaining uncertainty

| Check or obligation | Requirement status | Scope/rationale and evidence | Residual uncertainty |
| --- | --- | --- | --- |
| Fresh Mermaid rendering | Optional and objectively unrelated to record-only edits | No edited or added record contains a Mermaid fence; final current-root receipt lists changed Mermaid files. Existing diagram/source bytes are unchanged. | No new SVG render or current renderer result is claimed. |
| Separate installer/OS matrix rerun | Optional and objectively unrelated | Installer/distribution source and tests match the fully tested copy; full local suite retains installation tests. Prior exact-product four-job CI remains attributed preflight evidence. | No new cross-OS/shell or remote CI result is inferred. |
| Complete actual formal business/Closure and recovery evidence | Required and unmet | FL-1's original capture/independent rejection and FL-1R blocker remain preserved. Reviewer full business replay had temporary-storage errors; only bounded direct checks and native per-case output are credited. | Current Closure/recovery behavior is unqualified; no waiver. |
| Valid numeric score/package/index chain | Required and unmet | Original scores/addenda retain unsupported anchors and false format readiness. No synthetic index, passing total or accepted package is created. | Gate 4 and Host Acceptance remain unverified. |
| Independent final record Review | Required; completed for records only | [TASK-059-r1](rc4-review/RECORDS-REVIEW.md) passes all four axes; parent verifies submitted report/receipt hashes and all 313 approved input pins before integration. Original TASK-059 remains revision-requested. | No formal/candidate acceptance follows; original rejects and required evidence gaps remain. |

The [current RC4 decision](rc4-current-decision-20261204.md) remains NOT_RELEASE_READY.
Passing maintenance cannot offset any failed formal axis, open Major Protocol
finding, unrun recovery scenario or missing trust/evidence authority.
