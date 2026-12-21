# Contributing to LoopPilot

Thank you for improving LoopPilot! LoopPilot is an open-source, host-native,
runtime-free Skill. Contributions should stay compact, host-neutral, honest
about observed vs unverified behavior, and useful across both coding and
non-coding tasks.

## Quick Contribution Workflow

1. Read [`SKILL.md`](SKILL.md) and [`AGENTS.md`](AGENTS.md) to understand the
   core loop, mode selection, and authority rules.
2. Keep changes focused on a real failure mode, usability improvement, or
   protocol fix.
3. Run the fast local checks before opening a PR:

```text
python -m pip install -r requirements-dev.txt
python scripts/validate.py
python -m unittest discover -s tests -p "test_*.py"
git diff --check
```

4. In your PR description, briefly note what changed, which checks ran, and any
   host behavior that was or was not directly observed.

## Core Design Principles

- Keep instructions concise, actionable, and pure ASCII/LF where required.
- Preserve host-native Goal and Plan behavior without adding a competing
  planner or runtime dependencies.
- Keep `SKILL.md` within its target word/line budget (`1,500`–`2,000` words;
  `v1.2.0` pruned target `<= 1,880` words; combined `SKILL.md` + `AGENTS.md`
  `<= 590` lines).
- Keep completion claims honest (`Completed`, `Partially Completed`, `Blocked`,
  `Budget Stop`) and keep authorization action-specific.
- Keep `.looppilot/` templates inactive (no fictional active work, credentials,
  or fabricated test evidence).
- Keep relative Markdown links valid and Mermaid diagrams renderable.

## Optional Behavioral Evaluations

Contributors are welcome to test LoopPilot on any host or model they use
(Claude Code, Codex, Gemini CLI, GitHub Copilot, etc.). Use
[`tests/scenarios.md`](tests/scenarios.md),
[`tests/evaluation-rubric.md`](tests/evaluation-rubric.md), and the lightweight
templates under [`evaluations/templates/`](evaluations/README.md) if you want
to share real execution observations. Behavioral runs are encouraged for
evidence, not a bureaucratic barrier to opening a PR.
