# RC5 designation and prerequisite evidence — 2026-12-05

Status: verified local pre-commit preparation snapshot. The Reference is
locally finalized and is uncommitted at this snapshot. Formal requests: 0.
RC5 is NOT_RELEASE_READY. The subsequent C03 commit is verified separately
from Git; this dated snapshot does not own later commit or run status.
This report does not establish Host Acceptance or release authority.

## Observed source and environment

- Product commit: `b3e50db1242398e685805413ec07237aaa3929d1`.
- Product tree: `a7e66319f22aa52e98235e2b2fdcd0afe658ad9f`.
- Exact clean source: 316 tracked files checked against raw Git bytes.
- Host: `codex-cli 0.172.0`, native SHA-256 `3f42b12274b353ecb3ec555e6c8d0a43f6c6cb29c3a546179bc12dee4855deb6`.
- Configured labels: `gpt-6.1-sol`, `custom`, `https://anyrouter.top/v1`.
- Actual upstream model/provider/endpoint: unknown, not independently observed.
- Finalized Reference: `RC5-REF-CODEX-20261205`, actual local timestamp `2026-12-05T21:50:28+08:00`.

Source freeze's earlier complete local regression is attributed to the preserved
freeze report/receipts: 1,374 unique IDs, no failures/errors/skips. That run used
the candidate working tree; it is not a remote CI or a clean-source result.
The new clean-source static, Skill quick, historical audit and diff checks each
exited 0. The initial clean-baseline full run was stopped after independent Review
identified the need for complete discovery including the new records. Its
partial output and nonzero stopped-process receipt are preserved, not reported
as PASS. Complete final-record preview discovery passed: 1,374 unique IDs match
fresh discovery, failures/errors/skips 0, exit 0. Elapsed time was 2515.967
seconds. All 317 pre-run source/record pins remain unchanged through execution
and postchecks. The four operative records and all product/test/workflow bytes
remain fixed. Only this report's observed result metadata is updated afterwards
and separately bound by fresh public checks and final pins; no full suite on
later metadata bytes is claimed.

## Observed official installed baseline

Official Windows PowerShell 5.1 `install.ps1` installed into a new owned
destination from the clean frozen source, exit 0. `status.ps1` returned CURRENT,
exit 0. All 84 managed files equal their baseline Git blobs and receipt pins.
The whole installed tree, including unmanaged content, returned C2_CLEAN,
exit 0. This verifies a task-owned installation; default installed-Skill
promotion and final-arm execution are separate unperformed actions.

Hash B: `2f5f37ee7535915c146c572c32c4a6d6633bba1db46fd362879379ba9b686bac`.
Definition: existing HB-1 raw `.looppilot-installation` receipt SHA-256.
Distribution token: `unreleased`, unchanged from the baseline.
New preparation input-basis receipt: `0f3909b9a66a64858023a236bbd6a5535f246ddb78dc97cf196f9a840fed5959`; 25 prompt/seed/criterion files
verified against unchanged business inputs. This is neither a qualified final
kit nor a numeric score or trust/index receipt.


Windows PowerShell 5.1/Git Bash and PowerShell 7/Git Bash official install,
status, update and uninstall lifecycle probes passed on the unchanged clean
baseline. Both shells matched exact Git payload/receipts, preserved a user-owned
sentinel, and checked installed C2. These new smoke probes follow the complete
repository suite; they do not stand in for Ubuntu/macOS/Python 3.12 remote CI.

Remote query evidence is `ci-query-receipt.json`: exact dated read-only commands,
branch/result and intended source head/tree. The intended tested head is
`b3e50db1242398e685805413ec07237aaa3929d1`; workflow raw SHA-256 is
`b49632a032febddb73ccb58438fb2d05080f860b6184b65a8afa128d99b60188`.
`CI-REQUEST.md` prepares the separate exact-head branch push. No remote CI pass
or push is claimed. The first sandbox HTTPS credential error is attributed
to retained tool output; its local raw log/receipt was not captured. That
original-capture gap is disclosed, not reconstructed. The later successful
dated query receipt supplies the bounded branch/run observation.
`ci-origin-query-receipt.json` separately records the exact main-checkout cwd,
origin URL and fresh branch query; the original receipt is unchanged.

## Preserved infrastructure incidents

The first local clone was denied while Git's shell tried to create a Windows
signal pipe. A new native-environment attempt created the independent exact
clone; original failure logs remain intact.

The first official PowerShell 5.1 install exited 1 because inherited PowerShell
7 module directories prevented `Get-FileHash` discovery. A two-variant read-only
diagnostic observed inherited-path failure (exit 1) and host-default module
discovery (exit 0). The corrected child environment removes that inherited
module variable and uses a new destination; original installer bytes are
unchanged. These are infrastructure results, not protocol findings or passes. A first
focused unittest command also lacked discovery's tests/scripts import paths;
its four import errors are preserved. The corrected focused command supplies
those same paths without changing source, assertions or test selection.

## Evidence custody

Durable local packet:
`C:/Users/tutic/IdeaProjects/LoopPilot/.tmp/rc5-designation-20261205`.
Receipts include `source-preparation.json`, `environment-observation.json`,
`rc5-input-basis.json`, `installation-observation.json`,
`installation-receipt.txt`, command stdout/stderr and process receipts.
These are public preparation data, not producer trust or independent-human
custody. No credentials, private key or private reasoning were exported.
Independent final Review is pending at this snapshot. Source/environment/
installation pins are independently observed; owning Reviewer judgment and
Integrator readback must pass before the narrowly authorized designation commit.

## Required remaining gates and verification gaps

| Check | Requirement status | Observed boundary and rationale | Residual uncertainty |
| --- | --- | --- | --- |
| Complete final-record regression and postcheck | Required; observed pass | 1,374 unique IDs match fresh discovery, zero failures/errors/skips, exit 0; all 317 original pins stable | Windows CPython 3.13.13 only; later result metadata checked separately |
| Final result-metadata public checks and four-axis Review | Required before commit | Full operative-record boundary passed; final summary checks and owning Reviewer decision are separate | Approval must be observed before integration |
| C03 designation commit | Required before any formal arm | Latest explicit completion request covers this separate reviewed designation commit under C03; source baseline exists, records uncommitted | Verification and independent Review must pass before the narrow commit |
| Exact-source remote CI / Python 3.12 / Ubuntu and macOS matrix | Required before formal qualification | GitHub query returned no runs for the RC5 branch; push/workflow unperformed | Remote runner/platform/shell results unverified |
| Final-arm C1/C2 and prospective kit/scoring Review | Required before applicable formal launch | Task-installed C2 does not certify final native arm contexts or final helper contracts | No final-arm isolation or qualified final-kit evidence |
| Fresh Reviewer readiness and pre-run index authority | Required before formal launch | No new approved RC5 readiness/authority receipt is claimed | Same-account limitations and trust/index authority remain unmet |
| Formal packages, numeric B7 scores and approved external index | Required for Host Acceptance | All four formal arms remain not run | No acceptance evidence exists; unsupported anchors remain blocked |
| FL-1R real predecessor | Required before recovery arm | No qualifying new FL-1 checkpoint exists | No synthetic predecessor is substituted |
| New Mermaid rendering | Optional for unchanged diagram content; not rerun | No diagram source changes; prior rendered inputs/pins are separately attributed | No new renderer result claimed |
| Default installed-Skill promotion | Separate action, not performed | Task installation is observed; user default installation remains unchanged | No default-host loading observation claimed |

All required unmet checks remain unmet; no waiver is inferred from RC4 or the
previous source-freeze task. Original RC4 rejects, scores and two Major findings
remain preserved and unresolved. Same-human-account/filesystem and best-effort
blindness limitations remain. Unknown upstream identity alone is not a blocker.

Completed work: locally finalized RC5 Reference/decision/checklist/changelog,
complete 1,374-case record-preview regression, real official installation,
Windows 5.1/7 and Git Bash lifecycle observations, and exact-head CI operation
material. Final review/commit and required remote/formal gates remain separate.
Remaining gaps: the required running/pending/unmet checks in the table above.
Stop reason: this is an intermediate preparation record, not parent completion.
Best next action: finish current verification and independent Review, then
make the narrowly authorized reviewed designation commit; obtain separate
CI push authority before any remote update.
