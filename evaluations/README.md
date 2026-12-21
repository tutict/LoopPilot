# Evaluations

This directory provides lightweight, optional templates for contributors who
want to run and share real behavioral evaluations of LoopPilot on their own
host and model setup.

## Optional Templates

- [`templates/environment.md`](templates/environment.md) — record host, version,
  model, commit, loading mode, and environment limits.
- [`templates/prompt.md`](templates/prompt.md) — record exact task input and
  input boundary.
- [`templates/trace.md`](templates/trace.md) — link observed execution outputs.
- [`templates/score.md`](templates/score.md) — score observed behavior against
  [`tests/evaluation-rubric.md`](../tests/evaluation-rubric.md) and
  [`tests/scenarios.md`](../tests/scenarios.md).
- [`templates/mutation-probe.md`](templates/mutation-probe.md) — optional,
  evaluation-only template for injecting controlled logic faults into an
  isolated copy when checking whether a candidate improves regression-test
  fault detection.

## Cross-Host Evaluation Harness

- [`harness/README.md`](harness/README.md) — zero-dependency repository-only
  Python harness (`seeds.py`, `runner.py`, `evaluator.py`) providing eleven
  deterministic matched-pair fixtures (`pair1`–`pair11`, including Full Loop
  governance, vertical-slice integration, and cross-session Checkpoint recovery),
  isolated LF-normalized two-arm execution across CLI hosts, trajectory checks,
  and controlled mutation probes. Strictly excluded from shipped Skill installations.

## Honesty Guidelines

- Record only directly observed behavior and clearly disclose any unverified
  limitations or host constraints.
- Do not infer rubric scores from specification prose or illustrative examples.
- Pre-release RC1–RC13 evaluation trials remain preserved in Git history.
