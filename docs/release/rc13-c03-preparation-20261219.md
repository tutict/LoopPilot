# RC13 C03 Preparation Evidence -- 2026-12-19

Status: C03 preparation ready for independent review and designation commit
(`NOT_RELEASE_READY`; zero RC13 model starts, zero signatures, zero acceptance
claims).

## Committed RC13 Product Baseline

- Branch: `codex/rc13-v1-final`
- Product commit: `09315b274bb876e79f4ffb17fb5acda44eb9426c`
- Product tree: `0d2c18bfe755858c7e33276f738e4916c35e1561`
- Managed runtime payload: 74 tracked files, payload SHA-256
  `8e95c6f94ecbf135ae9cf9720b105a2882740822fc90f594a452a0b39992df33`
- Prior C1 independent review: `TASK-248` (`approved`, 4/4 axes pass)
- Source details: [RC13 source preparation](rc13-source-preparation-20261219.md)

## Exact-Source Remote CI Matrix

- GitHub Actions run: `50473034934` (`Validate`, `conclusion: success`,
  `headSha: 09315b274bb876e79f4ffb17fb5acda44eb9426c`)
- Verification receipt: `.tmp/rc13-ci-50473034934/CI-VERIFICATION-RC13.json`
  (SHA-256 `5743abb1c3eb6ad2ccf2a400cea3609cc3126b39756c499df866e32108be2e45`)
- Jobs observed:
  1. `validate` (`155738221569`): `Ran 1431 tests` OK, zero skips, Phase 4/5/7
     and YAML rejection checks OK, `Static validation passed`, Mermaid rendering
     OK.
  2. `Installation (macos-system-bash)` (`155738221750`): `PASS`, 74 managed
     files matching `8e95c6f9...`, 121/121 tests OK.
  3. `Installation (windows-powershell-5)` (`155738221761`): `PASS`, 74 managed
     files matching `8e95c6f9...`, 121/121 tests OK.
  4. `Installation (windows-powershell-7)` (`155738221815`): `PASS`, 74 managed
     files matching `8e95c6f9...`, 121/121 tests OK.
  - Ubuntu installation artifact (`installation-ubuntu`): `PASS`, 74 managed
    files matching `8e95c6f9...`; total 32/32 native lifecycle operations PASS.

## Model-Free Native Controls (`codex-cli 0.172.0`)

- Official release-mode install (`1.0.0-rc13`, `CURRENT`):
  `C:\tmp\lprc13-093-20261219\common\COMMON-INSTALLATION.json`
  (SHA-256 `3fcc0277259b96038074774f7de5ff9785d0807d10463775848a8793531ef6a8`).
- Basic controls (`14/14 PASS`, 0 model requests):
  `.tmp/rc13-ci-50473034934/RC13-BASIC-CONTROLS-20261219.json`
  (SHA-256 `34bf2195c19133fbae868f26ae3858300432a0de59aef71eda2d926efcf4f1c4`).
- Permission & CNG-isolation controls (`14/14 PASS`, 83 selected Skill files
  unchanged, `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`, 0 model requests, 0
  signatures):
  `.tmp/rc13-ci-50473034934/RC13-PERMISSION-CONTROLS-20261219.json`
  (SHA-256 `6b5fc3cbb21047e4fe67aabf9a3aff697b094c3d7fbbe0aac0c3c223ab8cc87c`).
- Existing CNG parent key witness (open/release only, 0 private export, 0
  signatures):
  `.tmp/rc13-ci-50473034934/RC13-CNG-PARENT-WITNESS-20261219.json`
  (SHA-256 `2295c4e8d3c02c5d00aaa08491b76f8720e009339b59598a008e8e1cf8e38c56`).

## Remaining Unverified Gates

Stage 2 collaboration/recovery runs, Stage 3 four formal arms (`IMP-1`, `LW-1`,
`FL-1`, `FL-1R`), independent blind v4/B7 scoring, operator-pinned external
`approved-index.json`, and Reference Host Acceptance remain required and
unverified at C03.
