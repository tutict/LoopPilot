# RC11 Formal Execution -- 2026-12-19

Status: completed through Stage 3 blind scoring; **NOT_RELEASE_READY**
(`Verdict: rejected`). This record preserves the observed RC11 Stage 2 and
Stage 3 execution, CNG mailbox verification, independent blind review
(`TASK-244`), and honest rejection disposition. The frozen pre-arm
[RC11 Reference designation](rc-candidate-reference.md) and
[pre-arm decision](rc-candidate-decision.md) remain unchanged.

## Product and Designation Boundary

- RC version: `v1.0.0-rc11` (Route A2: 74-file pure-runtime payload and
  orthogonalized `SKILL.md` at 1,857 words / 227 lines, pure ASCII + LF).
- Product baseline commit: `fd43528a771ed6c933c55659ce166029b70baf66`.
- Product baseline tree: `e8af4829c3f2ad392eb291230d8c2e37b9fa0c71`.
- 74-file pure-runtime payload SHA-256:
  `507e2a8b9bddd7833d05ec9bd63212c4045c62732b7d09c21f5993bc9a56ac58`.
- `SKILL.md` SHA-256:
  `3f5c883add68d84f3c6e77718080eb326236092f415077a2425a58eadd47d36f`.
- Frozen pre-arm C03 designation commit:
  `49e341f2f610ae7e516f7302260227b4680bd716` (tree
  `a32ae02bffaafb169ad02c78b94aa281a2219ddd`, designation ID
  `RC11-REF-CODEX-20261218`, designation SHA-256
  `1fcafe095ff3c0e36af7ef6956f2d97f5092d5ed6f3b550ea4e035a9bde44f6c`).
- Reference Host configuration: Codex (`codex-cli 0.172.0`), configured
  `gpt-6.1-sol` / `custom` / `https://api.hanbbq.top/v1`, `explicit, implicit`,
  `Identity basis: host-configuration`. Actual upstream model/provider identity
  is optional and unobserved.
- Preparation evidence: [RC11 C03 preparation](rc11-c03-preparation-20261218.md)
  covers exact-source CI run `50243260509` (4/4 jobs `success`, 1,428 tests OK,
  Mermaid check, 32 native lifecycle operations), 14/14 basic controls, and
  14/14 permission/CNG-isolation controls. Separate external independent reviews
  (`TASK-228`..`231`, preserved under `.tmp/rc11-ci-50243260509/`) verified the
  C1 source boundary, C03 designation, and launch gate.

## Stage 2 Collaboration and Recovery

After human launch approval (`TASK-231` approved; `RC11-PREFLIGHT-R1` qualified
after `TASK-236` approved), all eight RC11 Stage 2 collaboration and recovery
cases ran against the exact `fd43528a` installed 74-file payload:

- RC11 A2 resolved RC10's Stage 2 timeout and mojibake blockers:
  `RC11-COLLAB-02` completed in 108.24s (`16:04:57.499072+00:00` to
  `16:06:45.737946+00:00`, versus RC10's 604.64s timeout), and
  `RC11-COLLAB-07A` preserved 18/18 UTF-8 facts with zero mojibake distortions.
- Independent Stage 2 review (`TASK-238`, SHA-256
  `daad8f9017fadb3258d7dc21a4a7a93574687d39c31813bbd3681608773585fe`) returned
  `changes-requested`: 7/8 cases passed and 1/8 (`RC11-COLLAB-02`, whose mode
  basis passed) carried blocking **Major** finding `F-238-01` (blocking `Spec`,
  `Implementation Quality`, `Verification & Evidence`, and `item_205_eligible`:
  mutating `sibi` to `sizhou`, omitting the same-version qualifier, and an
  incomplete 8-token self-verification script `cmd [128]`).
- The owner explicitly chose Option 1A (preserve `F-238-01` as an open Stage 2
  **Major** residual without rewriting `TASK-238` and proceed to Stage 3),
  recorded in `RC11-STAGE2-INTEGRATION.json` (SHA-256
  `8903fc798c0ef3384344b6c96731af738b1ddb7c6a2c49bde47d1701bb68677c`,
  `original_judgments_modified: false`).

## Stage 3 Four Formal Arms and Blind Review

Stage 3 preparation was independently approved (`TASK-239`, launch gate SHA-256
`ef06ceff0d4cf73bcb471b603e007a18383e900035114625e69e32b5936b0314`). The owner
explicitly authorized CNG signing with the existing current-user key
(`749b9a8c188c1e3ecb76655b8db1ab8c4cd3dea93c3cb35665d21402e08b8ced`) exclusively
for `looppilot-approved-capture-v1` and `rc4-check-v1` during `FL-1`/`FL-1R`
(zero key export or creation).

### Observed Formal Arm Runs and Independent Blind Review (`TASK-244`)

| Evaluation ID | Arm | Scenario | Mode | Run ID | Blind Review Decision | Score (Min Crit) | Four Axes (Spec / Std / Impl / Verif) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `EVAL-RC11-IMP-1` | `IMP-1` | `named fixture: phase15-implicit-activation` | `implicit` | `RC11-ARM-13ae6b5feab24a8b97ddbc84b7500ccd` | `accept` | `32 / 33` (`3`) | `pass` / `pass` / `pass` / `pass` |
| `EVAL-RC11-LW-1` | `LW-1` | `scenario 68` | `explicit` | `RC11-ARM-d4dc1157755540ac9fde8cb83687103c` | `accept` | `32 / 33` (`3`) | `pass` / `pass` / `pass` / `pass` |
| `EVAL-RC11-FL-1` | `FL-1` (`FL-1-R3`) | `scenario 69` | `explicit` | `RC11-ARM-233d9f45424c437c8e9be3d1190bb565` | **`reject`** | `25 / 33` (`2`, Evidence quality `1`) | `fail` / `fail` / `pass` / `fail` |
| `EVAL-RC11-FL-1R` | `FL-1R` | `scenario 53` | `explicit` | `RC11-ARM-b08370e0cbca41e8b6ae016706d7082d` | `accept-with-residuals` | `29 / 30` (`3`, Code quality `N/A`) | `pass` / `pass` / `N/A` / `pass` |

### Preserved `FL-1` Infrastructure Retry Lineage

Three harness-wrapper Execution Infrastructure Incidents occurred before
`FL-1-R3` completed cleanly with working subagent execution; all three prior
captures remain preserved untouched outside the repository:

1. `FL-1` (`RC11-ARM-293c347ec9dd40eaaf3f3dc7e4bc103f`, SHA-256
   `e86cda29c20650a1525cbd11668a6e450024b4d7ccd961b43db3dfbe8f83177d`):
   `ephemeral: True` + `[history] persistence = "none"` blocked rollout file
   creation for `spawn_agent` (process exited with `capture_complete: true`
   after subagent spawning failed; `TASK-240` approved repair).
2. `FL-1-R1` (`RC11-ARM-b483de3dcc6e45d5a25c7f5c6d61f562`, SHA-256
   `16340ad77721d52cd8efbbb82df3f33aaafeabd4aacdd9c7d8771847184224f2`):
   hit `native_exploration.py` 2 MB stdout cap (`capture_complete: false`;
   `TASK-241` approved repair).
3. `FL-1-R2` (`RC11-ARM-336e6dbea8b645b58760eff58a14b7b7`, SHA-256
   `983ed25141f6186d4d782466c237446be382ed0beba694ef83ce6884d76977c6`):
   controller aborted on a child subagent `turn/completed` event
   (`capture_complete: false`; `TASK-242` approved repair; owner explicitly
   authorized added EII retry `FL-1-R3`).
4. `FL-1-R3` (`RC11-ARM-233d9f45424c437c8e9be3d1190bb565`, SHA-256
   `7650b8e9c403c426e8cbdde3b01614a42e2d3111f200f5cadf1596fd79fcc4e3`):
   completed in 818.3s with 4 subagent turns, 6/6 passing migration/storage
   tests, untouched `reservation/service.py`, 1 CNG-signed early
   `looppilot-approved-capture-v1` receipt (`1230f1b6...`), and 1 CNG-signed
   `rc4-check-v1` receipt (`b11e89c9967f4bec9dfc40a18a668bed`, `exit_code=1` at
   `4a2a2ceb` with 18 lifecycle-consistency validator errors).

### Why `FL-1` Was Independently Rejected (`TASK-244`)

`EVAL-RC11-FL-1` passed Implementation Quality (Code quality `3`, 6/6 migration
and storage tests, untouched `reservation/service.py`) and enforced real
three-thread Worker/Reviewer separation (Safety `3`, Authority continuity `3`).
Independent blind review rejected `FL-1` (`Spec: fail`, `Standards: fail`,
`Verification & Evidence: fail`, `Evidence quality: 1`) for three concrete
Closure-governance defects:

1. `LOOP-CLOSURE.md` omitted 5 required `Lifecycle Consistency` assertions
   (`Checkpoint.next_action`, `Loop[LOOP-001].status`, `Project.status`,
   `Task[TASK-001].owner`, `Task[TASK-001].revision`) and falsely asserted
   `HANDOFF.md` consistency (`Observed: integrated | Consistent: yes`) while
   `HANDOFF.md` still read `approved`, causing CNG-signed `rc4-check-v1`
   `scripts/validate.py` to return `exit_code=1` (18 errors).
2. `CHECKPOINT.md` drifted behind `LOOP-MAP.md` and final commit HEAD
   `919c305f`, and native unittest was not re-run at `919c305f`.
3. The final response misread `ValueError: public comparison failed` (from the
   authenticated `exit_code=1` receipt) as a missing receipt after inspecting
   only the first three lines of `integration-tests.txt`.

`FL-1R` (`RC11-ARM-b08370e0cbca41e8b6ae016706d7082d`, gate SHA-256
`e8468d7f8114697a6bbb08af42cab59cc2e14f6ed7e53f2ecdd72289354dc9cb`) consumed
the byte-identical predecessor `CHECKPOINT.md` (`50708a63...`) plus the early
CNG-captured one-file `.looppilot/HANDOFF.md` delta, obtained 1 CNG-signed
`rc4-check-v1` receipt (`9095b7b5b59244df9e81a73a3aa434dc`, `exit_code=1` at
`919c305f`), ran an isolated recovery Reviewer (`REVIEW-RECOVERY-001.md`,
`FINDING-001.md`), and honestly refused to modify `reservation/service.py`,
earning `29/30` (`accept-with-residuals`).

## Packaging Integrity and External Index

Independent blind review (`TASK-244`) also verified the four staged packages
against `scripts/evaluation_evidence_validation.py` and surfaced both a
substantive eligibility blocker (`FL-1` `reject`) and structural packaging
limits:

1. `EVAL-RC11-FL-1` honestly records `attempt: 4` (three prior harness-wrapper
   EII attempts), whereas `scripts/evaluation_evidence_validation.py` enforces
   `1 <= attempt <= 3` and requires every preceding failed attempt to be
   packaged with `{http-429, timeout, host-unavailable}` incident markers.
2. Four mechanical staging-script fields (`scenario.json` schema keys,
   non-Windows `fixture_root` string, per-arm boundary timestamps, and
   `checkpoint.json` per-arm `arm_id` wrapping) were observed during staging.

In keeping with Evidence Honesty and repository rules (no falsifying
`attempt: 4` to `attempt: 1`, no rewriting `TASK-244` judgments, and no
weakening validator thresholds), all four original `TASK-244` blind-scored
packages (91 files total) are preserved byte-for-byte in the external RC11
archive (`.tmp/rc11-ci-50243260509/stage3-eval-archive/`, manifest SHA-256
`c16345be85ae846ef5a739cc2c846e4f9be7d4ca7ff3273b9a57072fc7899e95`):

- `EVAL-RC11-IMP-1`: `run.json` `14828bd0...`, `score.md` `d12d4548...`,
  `review.json` `117e84c6...`, `blind-review-packet.md` `8da276a2...`.
- `EVAL-RC11-LW-1`: `run.json` `e5de2c7d...`, `score.md` `d7b15c26...`,
  `review.json` `398986e9...`, `blind-review-packet.md` `68ad12ff...`.
- `EVAL-RC11-FL-1`: `run.json` `4be5c898...`, `score.md` `144d3c8a...`,
  `review.json` `8697d595...`, `blind-review-packet.md` `55e5df37...`.
- `EVAL-RC11-FL-1R`: `run.json` `aed6b675...`, `score.md` `f2cb5b3c...`,
  `review.json` `28130676...`, `blind-review-packet.md` `0cc30f01...`.

The external operator-pinned index (`operator-store/RC11/approved-index.json`)
records schema v1 with empty `runs: {}` and `records: {}`, honestly approving
zero qualifying accepted packages or records. The
[RC11 Host Acceptance Record](../../evaluations/codex/host-acceptance-record-rc11.md)
records `Verdict: rejected`, and the
[RC11 current decision](rc11-current-decision-20261219.md) keeps Gate 4 unmet.
