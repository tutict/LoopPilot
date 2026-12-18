# RC11 Source Preparation (A2 Evolution) — 2026-12-17

Prepared product version: `1.0.0-rc11`. Status: `NOT_RELEASE_READY`.
RC11 opens a distinct successor source boundary after RC10 Stage 2 independent review
(`TASK-226`) honestly returned `rejected` (6/8 passing, 2/8 rejected: `RC10-COLLAB-02`
behavioral 600s budget exhaustion and `RC10-COLLAB-07A` GBK mojibake leading to 4
factual distortions in `OUTLINE.md`), with zero waivers and zero Stage 3 model starts
on RC10.

## Source Changes (Option A2)

1. **Runtime Payload Slimming (`distribution/managed-files.txt`)**:
   - Narrowed the official managed runtime payload from 85 files to a pure runtime
     surface (74 tracked files), excluding repository development, CI, and historical
     calibration/migration assets (`.github/workflows/validate.yml`, `CHANGELOG.md`,
     `CONTRIBUTING.md`, `docs/baseline-evidence-and-verification-surface.md`,
     `docs/design-rationale.md`, `docs/evaluation-synthesis-and-protocol-calibration.md`,
     `docs/final-assignment-behavioral-evidence.md`, `docs/final-protocol-calibration.md`,
     `docs/full-loop-migration-plan.md`, `docs/mmgh-behavioral-evidence.md`, and
     `docs/phase9-second-protocol-calibration.md`).
   - Updated `docs/installation.md` layout tree and `tests/test_distribution.py` to
     enforce the pure runtime boundary while preserving all relative links from
     `SKILL.md` and `docs/skill-collaboration.md`.

2. **`SKILL.md` Compression, Orthogonalization, and RC10 Behavioral Fixes**:
   - Compressed and orthogonalized `SKILL.md` from 2,492 words / 321 lines down to
     1,857 words / 227 lines (well within the 1,500–2,500 word and 590 combined
     line budgets), removing cross-section repetition while retaining every required
     invariant and authority boundary.
   - Added a deterministic Mode Selection table (`No Implementation`, `Lightweight`,
     `Full Loop`) and an explicit **Single-File Sandbox Self-Sufficiency** clause so
     strict host sandboxes blocking sibling Skill subdirectory reads can complete
     bounded Lightweight loops honestly.
   - Added an explicit **Encoding & Readability Guard** in `SKILL.md` and
     `docs/skill-collaboration.md` addressing `RC10-COLLAB-07A`: never guess,
     reconstruct, or paraphrase mojibake-garbled numbers, terms, or qualifiers; read
     exact UTF-8 bytes or block affected work.
   - Added an explicit **anti-redundant-recheck stop rule** in `SKILL.md` and
     `docs/skill-collaboration.md` addressing `RC10-COLLAB-02`: once final bytes pass
     all required checks, stop promptly instead of spending budget re-running
     equivalent checks on unchanged outputs.

3. **Regression Coverage (`tests/test_rc11_a2_evolution.py`)**:
   - Added dedicated automated tests covering the compressed word-count target,
     deterministic mode table, single-file sandbox self-sufficiency, encoding guard,
     anti-redundant-recheck stop rule, and pure runtime payload separation.

## Preserved Historical Records and Remaining Gates

- Frozen RC10 reference and decision records are preserved byte-for-byte in
  [RC10 Reference snapshot](rc10-reference-preserved-20261217.md) and
  [RC10 Decision snapshot](rc10-decision-preserved-20261217.md), as well as Git
  history (`2267a25` / `4061a93`). RC10 remains `NOT_RELEASE_READY` / `unverified`.
- RC11 source commit, committed-source CI/native installation matrix, separate RC11
  C03 Reference designation, same-version Stage 2 collaboration + recovery runs,
  Stage 3 four formal arms (`IMP-1`, `LW-1`, `FL-1`, contingent `FL-1R`), blind
  scoring, approved external index, Reference Host Acceptance, and final release
  authorization remain required and unverified.
