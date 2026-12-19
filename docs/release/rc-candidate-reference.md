# RC Candidate Reference Designation -- v1.0.0-rc13

- RC version: v1.0.0-rc13
- Successor ID: OPTION-B-REFERENCE-2026-10-24
- Successor policy: docs/release/option-b-reference-successor.md
- Policy version: option-b-successor-v1
- Reference designation ID: RC13-REF-CODEX-20261219
- Reference Host: Codex
- Other eligible Host: Claude Code
- Other Host role: Candidate Host, current RC13 unverified disclosure
- Designation state: finalized-before-acceptance
- Designation date: 2026-12-19
- Finalized at: 2026-12-19T18:15:00+08:00
- Formal acceptance arms at designation: none
- Reference host version: codex-cli 0.172.0
- Identity basis: host-configuration
- Model identity: gpt-6.1-sol
- Provider identity: custom
- Endpoint identity: https://api.hanbbq.top/v1
- Configured model: gpt-6.1-sol
- Configured provider: custom
- Configured endpoint: https://api.hanbbq.top/v1
- Upstream identity limitations: These are actual selected configuration labels only. Actual upstream provider and model identity are optional and unobserved; no upstream identity or service-wide compatibility is certified.
- Skill loading mode: explicit, implicit
- RC baseline commit: 09315b274bb876e79f4ffb17fb5acda44eb9426c
- RC baseline tree: 0d2c18bfe755858c7e33276f738e4916c35e1561

This one RC13 combination was recorded after current CI/native installation and
model-free control evidence and before any formal RC13 arm. The product baseline
identifies the tested 74-file pure-runtime payload; the separately authorized
C03 designation commit records this metadata outside the managed payload.

Current Git-source CI run `50473034934` passed all four jobs (`1,431` full
tests, zero skips, Mermaid rendering, and 32 native lifecycle operations across
four platforms, 3x121 native tests OK) binding 74 managed files to payload
`8e95c6f94ecbf135ae9cf9720b105a2882740822fc90f594a452a0b39992df33`. Fresh
model-free controls passed basic 14/14
(`34bf2195c19133fbae868f26ae3858300432a0de59aef71eda2d926efcf4f1c4`) and
permission/CNG-isolation 14/14
(`6b5fc3cbb21047e4fe67aabf9a3aff697b094c3d7fbbe0aac0c3c223ab8cc87c`) on native
`codex-cli 0.172.0` with all 83 selected Skill files unchanged. These
observations are preparation/maintenance evidence only.

The declared loading-mode set is `explicit` and `implicit`. Each formal run must
bind one atomic mode. The selected profile derives from the unchanged permission
template `bc3790066dee339c1123349db9959d1f12d7c33022f99e56ffb3a4ad20ff7779` and
helper `6d3e71c57e35448467fe47aa1b60980105b082be17c983d6085193847c222b07`.

[Current preparation evidence](rc13-c03-preparation-20261219.md) preserves the
exact RC13 source, CI, and model-free control scope. Same-source Stage 2
collaboration/recovery runs, Stage 3 four formal arms, numeric blind scoring,
approved external index, and qualified Reference Host Acceptance remain
required and unverified.

Frozen RC11 records remain preserved byte-for-byte in
[RC11 Reference snapshot](rc11-reference-preserved-20261219.md) and
[RC11 Decision snapshot](rc11-decision-preserved-20261219.md), along with
[RC11 formal execution](rc11-formal-execution-20261219.md),
[RC11 current decision](rc11-current-decision-20261219.md), and
[RC11 Host Acceptance Record](../../evaluations/codex/host-acceptance-record-rc11.md)
(`Verdict: rejected`, `TASK-244` / `TASK-246`). No historical judgment, finding,
or exhausted retry is changed.

Same-account/shared-filesystem, best-effort blindness, and software-key custody
limits remain. Other hosts are unverified for RC13. This metadata grants no
signing, index, launch, commit, push, merge, release, tag, or deployment
authority.
