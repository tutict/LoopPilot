# RC11 C03 preparation — 2026-12-18

Status: current combination recorded; owning C03 independent review, separately
authorized C03 metadata commit, and current human role/key/index/launch approval
remain pending. RC11 is `NOT_RELEASE_READY`.

The tested product commit/tree is `fd43528a771ed6c933c55659ce166029b70baf66` /
`e8af4829c3f2ad392eb291230d8c2e37b9fa0c71`. The official 74-file pure-runtime
payload digest is `507e2a8b9bddd7833d05ec9bd63212c4045c62732b7d09c21f5993bc9a56ac58`.
C03 modifies only four release metadata files under `docs/release/`, completely
outside the 74-file managed runtime payload.

## Current maintenance and preparation

CI run `50243260509` completed all four jobs successfully on this exact baseline
(`https://github.com/tutict/LoopPilot/actions/runs/50243260509`). The `validate`
job passed `1,428` full tests with zero skips, Phase 4/5/7 regression suites,
Mermaid rendering, and Ubuntu smoke lifecycle. Windows PowerShell 5.1, Windows
PowerShell 7, and macOS system Bash 3.2/PowerShell 7 native installation jobs each
passed `121` tests with zero failures, errors, or skips. All four downloaded
installation artifacts bind exact commit `fd43528a771ed6c933c55659ce166029b70baf66`
/ tree `e8af4829c3f2ad392eb291230d8c2e37b9fa0c71` and identical 74-file payload
`507e2a8b9bddd7833d05ec9bd63212c4045c62732b7d09c21f5993bc9a56ac58` across 32
lifecycle operations (`CI-VERIFICATION-RC11.json` digest
`80295a1cb880083882926ce1edb2a9940778a09ca53cc4f416adebde72e5f687`).

Fresh model-free native controls were executed on the exact RC11 committed baseline
with zero model threads/turns and zero signatures:

- Basic14 controls: **14/14 PASS** (`RC11-BASIC-CONTROLS-20261218.json`, digest
  `4c2048db88ec82b227cf7d08d8dc1e82a3e6787548e9e4fe253084d7acc21af1`).
- Permission14 + CNG existing-key isolation controls: **14/14 PASS**
  (`RC11-PERMISSION-CONTROLS-20261218.json`, digest
  `5bbfdf5a0f3aa0733245bd7fb98ff1407d2ea0c519ee96918bf7fe838f5e928a`; CNG parent
  handle witness `2295c4e8d3c02c5d00aaa08491b76f8720e009339b59598a008e8e1cf8e38c56`;
  `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` injected into child environments).
- Official `1.0.0-rc11` release-mode installation passed `status.ps1` `CURRENT`
  (`COMMON-INSTALLATION.json`, digest
  `79c8ab35000819a52ed4efdb0c85fb9228e95abdcfed8c7a21ac2726a1444b46`).
- Selected native 0.172.0 profile initialized and discovered exactly
  `loop-pilot`, `tdd`, `codebase-design`, and `edit-article`; all 83 selected files
  (74 managed + installation receipt + 8 domain skill files) remained unchanged.
- Permission template digest: `bc3790066dee339c1123349db9959d1f12d7c33022f99e56ffb3a4ad20ff7779`.
- Helper digest: `6d3e71c57e35448467fe47aa1b60980105b082be17c983d6085193847c222b07`.
- Selected permission-control configuration digest:
  `e474e15130123b3f6f6fdbd82b5bb99626de983046ef5730612eff3d0cd1fa61`.

## Remaining acceptance and authority

Reference metadata finalization time is `2026-12-18T15:25:06+08:00`; no formal
RC11 arm or Stage 2 collaboration session has started. Owning independent C03
review and a separately authorized C03 metadata commit precede formal RC11 work.
Frozen RC10 records and its Stage 2 `TASK-226` rejection remain preserved without
waivers or promotion.

Same-account/shared-filesystem, software-key custody, and best-effort blindness
limits remain. Same-source Stage 2 collaboration/recovery variants, Stage 3 four
formal arms (`IMP-1`, `LW-1`, `FL-1`, contingent `FL-1R`), blind numeric scoring,
approved external index, Reference Host Acceptance, current finding dispositions,
and v1.0 release remain required and unverified. No gate is waived and no new role,
mode, or acceptance layer is added.
