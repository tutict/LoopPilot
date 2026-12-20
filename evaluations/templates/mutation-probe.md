# Evaluation Mutation Probe

- Evaluation ID:
- Paired Run IDs (baseline vs. candidate):
- Scenario ID:
- Host and version:
- Model:
- Baseline LoopPilot commit / version:
- Candidate LoopPilot commit / version:
- Target files mutated (isolated copy only):
- Test command executed:

Use this optional template **only during Skill evolution or benchmark
evaluation** when a candidate claims to improve regression-test fault
detection. Mutation probes are NOT a default in-task verification requirement.
Always run mutants against an isolated copy or worktree, never against an
active user checkout.

| Mutant ID | File & Location | Mutation Description | Baseline Arm Result (`killed` / `survived` / `error`) | Candidate Arm Result (`killed` / `survived` / `error`) | Notes |
| --- | --- | --- | --- | --- | --- |
| MUT-1 |  |  |  |  |  |
| MUT-2 |  |  |  |  |  |
| MUT-3 |  |  |  |  |  |

- Baseline mutants killed / total:
- Candidate mutants killed / total:
- Surviving mutants requiring explanation:
- Reviewer decision (`accept` / `accept-with-residuals` / `reject` / `not-reviewed`):
- Reviewer:
- Disclosed limitations (sample size, host/model boundary, mutant selection bias):

Blank template rows are not scores or evidence. Small-sample mutation kill
rates are descriptive evidence for the evaluated fixtures and host/model
combination only; do not infer statistical reliability or cross-host
generalization. See the [evaluation guide](../README.md) and
[`docs/skill-evolution.md`](../../docs/skill-evolution.md).
