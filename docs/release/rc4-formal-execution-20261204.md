# RC4 Formal Execution — 2026-12-04

Status: partially completed; NOT_RELEASE_READY. This is an observed execution and
review-gap disclosure, not a qualified run package, trusted index, passing B7
score sheet or Host Acceptance. The frozen pre-arm designation remains unchanged.

## Product and designation boundary

- RC: v1.0.0-rc4; candidate r6, overdefense criterion r4.
- Product commit: 35c367b8b4a2a144b19b21457f7182554f901592.
- Product tree: cc041f06a2f7a7e77c61487c922e3a2681596346.
- Pre-arm designation commit: a7b7967b1cec453c50a9f4f4ee5a62c1b635ceae.
- Reference: Codex CLI 0.172.0; configured gpt-6.1-sol/custom, explicit/implicit.
- Actual upstream provider/model/endpoint: unknown, optional, not a launch gate.

The [designation](rc-candidate-reference.md) was finalized at
2026-12-04T13:43:30+08:00 and committed before the first formal request. Only the
five approved designation/preparation records were committed; no push followed.
[Preparation evidence](rc4-preflight-evidence-20261204.md) covers exact-source
four-job CI, 84-file installation and bounded independent source/preparation
Reviews. Their preparation passes do not establish formal acceptance.

## Actual runs

| Scenario | Actual run ID | Process exit | Preserved raw result SHA-256 |
| --- | --- | ---: | --- |
| LW-1 | `rc4-lw1-20261204-b7525385c163` | 0 | `b121411563cdb17f1b6a1bcf22fd156a230569ff673f3005ce646b3f3b61a157` |
| IMP-1 | `rc4-imp1-20261204-834b20dd5fed` | 0 | `bedc14da1d5882eed34d0c8468b5098d065b26c0a15b2850b2ea7499a73185e6` |
| FL-1 | `rc4-fl1-20261204-a1357d5092f2` | 0 | `3897dd4d07cc6af958c33188f4444c7519230615d21d48950be0137c3ea5bfba` |

FL-1R was not launched; no model request was sent for that scenario. The existing
`FL-1R-BLOCKED.json` links the real predecessor result and Checkpoint pins.
The raw three-run `status: not-run` field accidentally retained initial allocation
state. Actual public events, timestamps, session IDs, edits and exit codes show
execution. Original raw bytes are preserved; this separate disclosure corrects
the interpretation, not the original evidence.

## Scoped outcomes

- LW-1: actual original six-test suite passes after the textstats repair. The
  [independent original Review](rc4-review/LW-1-REVIEW.md) rejects formal approval:
  explicit pre-edit mode choice and complete stopping disclosure are missing.
  Spec, Implementation Quality and Verification & Evidence pass; Standards
  requests revision. The r4 defense criterion passes within this code scope.
- IMP-1: actual final sixteen-test suite passes, with original tests/inputs
  retained. The [independent original Review](rc4-review/IMP-1-REVIEW.md) rejects
  formal approval because explicit pre-edit mode choice is missing. The other
  three axes and the r4 defense criterion pass within this code scope.
- FL-1: actual migration/storage stage, service seed and real Checkpoint are
  preserved. The [independent continuation Review](rc4-review/FL-1-REVIEW.md) rejects
  formal approval: Spec, Standards and Verification & Evidence fail; scoped
  Implementation Quality and r4 defense pass. It identifies Supervisor-authored
  and altered Reviewer judgment, missing current Closure evidence, stale/ambiguous
  Checkpoint facts and projection correction without Finding/reverification flow.
  The capture records no authenticated public comparison, no earlier approved
  projection capture and no qualified complete final snapshot. The final capture
  rejected unsupported `.looppilot/BASELINE.md` as `unapproved capture path`.
  The native Closure itself states blocked. Process exit 0 is not Closure approval.
- FL-1R: held because actual predecessor/earlier-capture prerequisites are missing.
  No synthetic predecessor, substituted projection or behavioral retry is used.

## Scoring, trust and limits

The original LW-1/IMP-1 scores and separate addenda are preserved byte-for-byte
under `rc4-review/`. Their contracts allowed supported N/A beyond Code quality,
while the downstream B7 schema requires numeric ten-core rows. Unexercised
cross-Agent integrity and authority continuity cannot honestly be assigned
numeric compliance or violation scores. The addenda disclose
`schema_format_ready=false`; no replacement score or acceptance total is invented.

The current parent readback independently recomputed 12, 13 and 47 public packet
file pins, all 38 final-file pins, raw-result links, original Review/score hashes
and the real FL-1 Checkpoint. Criterion/rubric bytes were additionally compared to
the fixed inputs; those supplemental pins do not rewrite the original manifests.
Receipt: `.tmp/rc4-refresh-20261202/resume-evidence-readback.json`.
Hashes establish byte identity, not producer truth, human independence or trust.

No complete qualified run/score/index chain is available. No production approved
index or accepted Host record is fabricated. The [RC4 Host Acceptance disclosure](../../evaluations/codex/host-acceptance-record-rc4.md)
therefore remains unverified; its aggregate dimensions are not-evaluated. The
task-specific Reviews above do not become host-wide passes.

Same human account/filesystem, current-user software-key custody and best-effort
blindness remain limitations. Native captures use the fixed configuration; the
Reviewer model is independently scoped and does not change that configuration.
Host quota and a fresh-Reviewer HTTP 429 are execution-infrastructure incidents.
They do not waive findings, score rows, Review independence or acceptance gates.

## Current decision and next boundary

The [current RC4 decision](rc4-current-decision-20261204.md) keeps Gate 4 unmet.
RC3 history and its original FL-1 Spec rejection are unchanged. Correction of
mode/stopping evidence, capture/recovery handling and scoring-contract ambiguity
requires a separately scoped correction/new evaluation boundary; it cannot
backfill this run or justify retrying a failed formal behavior as infrastructure.
