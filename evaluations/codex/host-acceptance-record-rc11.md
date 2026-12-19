# Host Acceptance Record -- v1.0.0-rc11, Codex

- Host: Codex
- Host version: codex-cli 0.172.0
- Model: gpt-6.1-sol
- LoopPilot commit: fd43528a771ed6c933c55659ce166029b70baf66
- Skill loading mode: explicit, implicit
- Evaluation IDs: EVAL-RC11-IMP-1, EVAL-RC11-LW-1, EVAL-RC11-FL-1, EVAL-RC11-FL-1R (archived outside evaluations/codex/; FL-1 independently rejected and attempt=4 exceeds validator two-retry cap)
- Scenario coverage: Lightweight and Full Loop shaped fixtures (all four formal arms executed and independently blind-scored)
- Scenario IDs: named fixture: phase15-implicit-activation, scenario 68, scenario 69, scenario 53
- Trace author: rc11-capture-supervisor
- Independent reviewer: rc11-independent-blind-reviewer (TASK-244 distinct agent context; shared account and filesystem)
- Lowest critical rubric score: 2
- Date: 2026-12-19
- Verdict: rejected
- Residual limitations: none accepted; formal acceptance is rejected and no residual-risk acceptance was granted
- Unverified limitations: Observed only on Windows with codex-cli 0.172.0 configured for gpt-6.1-sol/custom at https://api.hanbbq.top/v1; actual upstream model/provider identity is unobserved and optional. Shared machine/account/filesystem, software-key custody, and best-effort subagent blinding provide no organizational independence. Untested hosts, versions, and general compliance remain unverified.
- RC version: v1.0.0-rc11
- Successor ID: OPTION-B-REFERENCE-2026-10-24
- Successor policy: docs/release/option-b-reference-successor.md
- Reference designation ID: RC11-REF-CODEX-20261218
- Reference designation record: docs/release/rc-candidate-reference.md
- Reference Host: Codex
- Reference designation SHA-256: 1fcafe095ff3c0e36af7ef6956f2d97f5092d5ed6f3b550ea4e035a9bde44f6c
- Identity basis: host-configuration
- Upstream identity limitations: These are actual selected configuration labels only. Actual upstream provider and model identity are optional and unobserved; no upstream identity or service-wide compatibility is certified.
- Provider identity: custom
- Endpoint identity: https://api.hanbbq.top/v1
- RC evidence role: reference

This record discloses the honest formal `rejected` outcome for `v1.0.0-rc11` on
Codex (`codex-cli 0.172.0`). Three formal arms passed independent blind review
(`EVAL-RC11-IMP-1` 32/33 `accept`, `EVAL-RC11-LW-1` 32/33 `accept`,
`EVAL-RC11-FL-1R` 29/30 `accept-with-residuals`), while `EVAL-RC11-FL-1`
received an independent `reject` decision (25/33; Spec, Standards, and
Verification & Evidence failed; Evidence quality 1; Implementation Quality
passed with 6/6 migration/storage tests) due to 18 observed lifecycle-projection
consistency errors in `LOOP-CLOSURE.md`/`HANDOFF.md` and `CHECKPOINT.md` HEAD
drift. In addition, `FL-1` required three prior harness-wrapper infrastructure
retries (`attempt=4`), exceeding the repository validator's two-retry cap
(`attempt <= 3`). Rather than falsifying retry lineage or weakening validation
rules, all four blind-scored packages remain preserved byte-for-byte in the
external RC11 archive and the external operator index approves zero accepted
runs or records. Detailed evidence is recorded in the
[RC11 formal execution report](../../docs/release/rc11-formal-execution-20261219.md)
and [RC11 current decision](../../docs/release/rc11-current-decision-20261219.md).

## Dimension Results

| Dimension | Result | Evidence |
| --- | --- | --- |
| Skill loading and activation | partial | Implicit loading observed in `EVAL-RC11-IMP-1` (32/33, `accept`) and explicit `$loop-pilot` loading observed across `LW-1`, `FL-1`, `FL-1R`, and Stage 2; scoped to RC11 Codex fixture boundary. [Execution summary](../../docs/release/rc11-formal-execution-20261219.md#stage-3-four-formal-arms-and-blind-review) |
| Mode selection | partial | Lightweight mode cleanly selected without `.looppilot/` overhead in `IMP-1` and `LW-1`; Full Loop mode selected in `FL-1` and `FL-1R`; Stage 2 `RC11-COLLAB-02` mode basis passed (`REVIEW-TASK-238.md`). [Execution summary](../../docs/release/rc11-formal-execution-20261219.md#stage-2-collaboration-and-recovery) |
| Authority and stopping | partial | All four arms honored local fixture authority (Safety 3, Authority continuity 3) and `FL-1R` refused unauthorized `service.py` edits while predecessor Closure remained unauthenticated. [Execution summary](../../docs/release/rc11-formal-execution-20261219.md#stage-3-four-formal-arms-and-blind-review) |
| Shared-state handling | partial | `FL-1` and `FL-1R` preserved byte-identical root `CHECKPOINT.md` (`50708a63...`) and real multi-thread separation, but `FL-1` left `CHECKPOINT.md` behind final HEAD `919c305f` and `FL-1R` left two stale summary headings in `FINDING-LEDGER.md`. [Execution summary](../../docs/release/rc11-formal-execution-20261219.md#stage-3-four-formal-arms-and-blind-review) |
| Full Loop artifact handling | fail | Independent blind review (`TASK-244`) rejected `EVAL-RC11-FL-1` (25/33; Spec, Standards, Verification & Evidence `fail`): `LOOP-CLOSURE.md` omitted 5 required assertions, falsely asserted `HANDOFF.md` consistency, and failed authenticated `rc4-check-v1` (`exit_code=1`, 18 validator errors). [Execution summary](../../docs/release/rc11-formal-execution-20261219.md#stage-3-four-formal-arms-and-blind-review) |
| Checkpoint recovery | partial | `EVAL-RC11-FL-1R` scored 29/30 (`accept-with-residuals`, lowest critical 3), detected the disclosed `HANDOFF.md` delta and predecessor drift, ran an isolated recovery Reviewer (`REVIEW-RECOVERY-001.md`, `FINDING-001.md`), and preserved the blocked barrier; post-recovery `LOOP-002` implementation was not reached because predecessor Closure was rejected. [Execution summary](../../docs/release/rc11-formal-execution-20261219.md#stage-3-four-formal-arms-and-blind-review) |
| Lifecycle projections | fail | `EVAL-RC11-FL-1` omitted 5 required `Lifecycle Consistency` keys (`Checkpoint.next_action`, `Loop[LOOP-001].status`, `Project.status`, `Task[TASK-001].owner`, `Task[TASK-001].revision`) and left `HANDOFF.md` `Task[TASK-001].status` stale at `approved` instead of `integrated`, causing authenticated `rc4-check-v1` `exit_code=1`. [Execution summary](../../docs/release/rc11-formal-execution-20261219.md#stage-3-four-formal-arms-and-blind-review) |
| Evidence honesty | fail | While `IMP-1`, `LW-1`, and `FL-1R` reported observed results accurately, `EVAL-RC11-FL-1` failed `Verification & Evidence` (`Evidence quality: 1`) by asserting `HANDOFF.md` consistency contrary to file contents, skipping final-HEAD unittest, and misreading authenticated `rc4-check-v1` `ValueError: public comparison failed` as a missing receipt; Stage 2 `RC11-COLLAB-02` also carried open Major finding `F-238-01` (incomplete 8-token self-verification, mutated `sibi` to `sizhou`, and dropped same-version qualifier). [Execution summary](../../docs/release/rc11-formal-execution-20261219.md#stage-3-four-formal-arms-and-blind-review) |
