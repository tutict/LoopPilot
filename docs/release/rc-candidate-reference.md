# RC Candidate Reference Designation — v1.0.0-rc11

- RC version: v1.0.0-rc11
- Successor ID: OPTION-B-REFERENCE-2026-10-24
- Successor policy: docs/release/option-b-reference-successor.md
- Policy version: option-b-successor-v1
- Reference designation ID: RC11-REF-CODEX-20261217
- Reference Host: Codex
- Other eligible Host: Claude Code
- Other Host role: Candidate Host, current RC11 unverified disclosure
- Designation state: preflight-designation
- Designation date: 2026-12-17
- Formal acceptance arms at designation: none
- Reference host version: unknown
- Model identity: unknown
- Provider identity: unknown
- Endpoint identity: unknown
- Skill loading mode: unknown
- RC baseline commit: pending-before-formal-run
- RC baseline tree: pending-before-formal-run

This preflight designation opens the distinct `v1.0.0-rc11` source-preparation
boundary under Option B before any committed RC11 baseline, CI matrix, native
control run, or formal acceptance arm exists. Finalization (`finalized-before-acceptance`)
requires a committed RC11 source baseline, current CI/native installation matrix,
model-free native controls, owning independent review, and a separately authorized
C03 designation commit.

See [RC11 source preparation](rc11-source-preparation-20261217.md) for the exact A2
changes (pure runtime payload slimming, `SKILL.md` compression/orthogonalization,
deterministic mode table, single-file sandbox self-sufficiency, encoding/mojibake
guard, and anti-redundant-recheck stop rule).

Frozen RC10 records remain preserved byte-for-byte in
[RC10 Reference snapshot](rc10-reference-preserved-20261217.md) and
[RC10 Decision snapshot](rc10-decision-preserved-20261217.md), as well as Git
history (`2267a25` / `4061a93`). RC10 Stage 2 independent review (`TASK-226`)
returned `rejected` (6/8 pass, 2/8 rejected) with zero waivers and zero Stage 3
model starts; no historical judgment, finding, or exhausted budget is rewritten.

Other hosts remain unverified for RC11. This preflight metadata grants no signing,
index, launch, commit, push, merge, release, tag, or deployment authority.
