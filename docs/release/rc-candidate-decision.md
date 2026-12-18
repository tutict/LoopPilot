# RC Candidate Decision — v1.0.0-rc11

- RC version: v1.0.0-rc11
- Successor ID: OPTION-B-REFERENCE-2026-10-24
- Reference designation record: docs/release/rc-candidate-reference.md
- Reference Host: Codex
- Decision state: candidate-prepared-not-release-ready
- Decision date: 2026-12-18
- Gate 4: unmet
- Gate 5: all-named-candidates-recorded-or-disclosed-unverified
- Acceptance status: not-run
- Host/model identity status: unverified
- Release tag: not-created

The tested product is `fd43528a771ed6c933c55659ce166029b70baf66` /
`e8af4829c3f2ad392eb291230d8c2e37b9fa0c71` (74-file pure-runtime payload
`507e2a8b9bddd7833d05ec9bd63212c4045c62732b7d09c21f5993bc9a56ac58`). Its current
CI/native matrix (`50243260509`) and model-free basic14 + permission14 native
controls are observed; the owning C03 review, separately authorized C03 metadata
commit, and current human launch approval remain pending. This decision is
`NOT_RELEASE_READY`.

Codex is the designated Reference Host for this RC11 boundary. Claude Code retains
Candidate/unverified status. Gemini CLI, GitHub Copilot, and other named hosts
remain unverified for RC11. Configuration labels are `gpt-6.1-sol` / `custom` at
`https://api.hanbbq.top/v1`; actual upstream identity is unknown. No configuration
or maintenance PASS is Host Acceptance.

[Current preparation](rc11-c03-preparation-20261218.md) binds current RC11 source,
CI, and model-free control evidence. Same-source Stage 2 collaboration/recovery
variants, Stage 3 four formal arms, independent numeric blind scoring, approved
external index, current finding dispositions, and Reference Host Acceptance remain
required. Frozen RC10 records and its Stage 2 `TASK-226` rejection remain unchanged.
Release, deployment, merge, tag, and key export remain separately controlled.
