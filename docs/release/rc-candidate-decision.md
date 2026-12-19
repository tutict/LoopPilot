# RC Candidate Decision -- v1.0.0-rc13

- RC version: v1.0.0-rc13
- Successor ID: OPTION-B-REFERENCE-2026-10-24
- Reference designation record: docs/release/rc-candidate-reference.md
- Reference Host: Codex
- Decision state: candidate-prepared-not-release-ready
- Decision date: 2026-12-19
- Gate 4: unmet
- Gate 5: all-named-candidates-recorded-or-disclosed-unverified
- Acceptance status: not-run
- Host/model identity status: unverified
- Release tag: not-created

The tested product is `09315b274bb876e79f4ffb17fb5acda44eb9426c` /
`0d2c18bfe755858c7e33276f738e4916c35e1561` (74-file pure-runtime payload
`8e95c6f94ecbf135ae9cf9720b105a2882740822fc90f594a452a0b39992df33`). Its current
CI/native matrix (`50473034934`) and model-free basic14 + permission14 native
controls are observed; formal Stage 2 collaboration/recovery runs and Stage 3
four-arm acceptance have not started yet. This pre-arm decision is
`NOT_RELEASE_READY`.

Codex is the designated Reference Host for this RC13 boundary. Claude Code
retains Candidate/unverified status. Gemini CLI, GitHub Copilot, and other named
hosts remain unverified for RC13. Configuration labels are `gpt-6.1-sol` /
`custom` at `https://api.hanbbq.top/v1`; actual upstream identity is unknown. No
configuration or maintenance PASS is Host Acceptance.

[Current preparation](rc13-c03-preparation-20261219.md) binds current RC13
source, CI, and model-free control evidence. Same-source Stage 2
collaboration/recovery variants, Stage 3 four formal arms, independent numeric
blind scoring, approved external index, current finding dispositions, and
Reference Host Acceptance remain required. Frozen RC11 records and RC11's
`rejected` verdict (`TASK-244` / `TASK-246`) remain unchanged. Release,
deployment, merge, tag, and key export remain separately controlled.
