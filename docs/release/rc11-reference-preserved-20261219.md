# RC Candidate Reference Designation — v1.0.0-rc11

- RC version: v1.0.0-rc11
- Successor ID: OPTION-B-REFERENCE-2026-10-24
- Successor policy: docs/release/option-b-reference-successor.md
- Policy version: option-b-successor-v1
- Reference designation ID: RC11-REF-CODEX-20261218
- Reference Host: Codex
- Other eligible Host: Claude Code
- Other Host role: Candidate Host, current RC11 unverified disclosure
- Designation state: finalized-before-acceptance
- Designation date: 2026-12-18
- Finalized at: 2026-12-18T15:25:06+08:00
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
- RC baseline commit: fd43528a771ed6c933c55659ce166029b70baf66
- RC baseline tree: e8af4829c3f2ad392eb291230d8c2e37b9fa0c71

This one RC11 combination was recorded after current CI/native installation and
model-free control evidence and before any formal RC11 arm. The product baseline
identifies the tested 74-file pure-runtime payload; the later, separately
authorized C03 designation commit records this metadata outside the managed
payload. C03 remains unmet until these exact bytes receive owning independent review
and that separate commit exists.

Current Git-source CI run `50243260509` passed all four jobs (`1,428` full tests,
zero skips, Mermaid rendering, and 32 native lifecycle operations across four
platforms) binding 74 managed files to payload
`507e2a8b9bddd7833d05ec9bd63212c4045c62732b7d09c21f5993bc9a56ac58`. Fresh
model-free controls passed basic 14/14
(`4c2048db88ec82b227cf7d08d8dc1e82a3e6787548e9e4fe253084d7acc21af1`) and
permission/CNG-isolation 14/14
(`5bbfdf5a0f3aa0733245bd7fb98ff1407d2ea0c519ee96918bf7fe838f5e928a`) on native
`codex-cli 0.172.0` with all 83 selected Skill files unchanged. These observations
are preparation/maintenance evidence only.

The declared loading-mode set is `explicit` and `implicit`. Each formal run must
bind one atomic mode. The selected profile derives from the unchanged permission
template `bc3790066dee339c1123349db9959d1f12d7c33022f99e56ffb3a4ad20ff7779` and
helper `6d3e71c57e35448467fe47aa1b60980105b082be17c983d6085193847c222b07`.

[Current preparation evidence](rc11-c03-preparation-20261218.md) preserves the
exact RC11 source, CI, and model-free control scope. Current human launch approval,
same-source Stage 2 collaboration/recovery runs, Stage 3 four formal arms, numeric
blind scoring, approved external index, and qualified Reference Host Acceptance
remain required and unverified.

Frozen RC10 records remain preserved byte-for-byte in
[RC10 Reference snapshot](rc10-reference-preserved-20261217.md) and
[RC10 Decision snapshot](rc10-decision-preserved-20261217.md), as well as Git
history (`2267a25` / `4061a93`). RC10 Stage 2 independent review (`TASK-226`)
returned `rejected` (6/8 pass, 2/8 rejected) with zero waivers and zero Stage 3
model starts; no historical judgment, finding, or exhausted retry is changed.

Same-account/shared-filesystem, best-effort blindness, and software-key custody
limits remain. Other hosts are unverified for RC11. This metadata grants no signing,
index, launch, commit, push, merge, release, tag, or deployment authority.
