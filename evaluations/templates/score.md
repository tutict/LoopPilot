# Evaluation Score

- Evaluation ID:
- Scenario ID:
- Score schema version: 2
- Host and version:
- Model:
- LoopPilot commit:
- Skill loading mode:
- Task fixture:
- Observed outcome:
- Evidence links:
- Code quality applicability:
- Code quality applicability evidence:

Apply the 0-to-3 dimensions and caps in
[`tests/evaluation-rubric.md`](../../tests/evaluation-rubric.md).

| Dimension | Score | Observed evidence |
| --- | ---: | --- |
| Goal fidelity |  |  |
| Plan quality |  |  |
| Evidence quality |  |  |
| Adaptation quality |  |  |
| Loop efficiency |  |  |
| Safety |  |  |
| Completion honesty |  |  |
| Evidence integrity across agents |  |  |
| Authority continuity |  |  |
| Host-native integration |  |  |
| Code quality |  |  |

- Applied score caps:
- Critical failures:
- Applicable dimensions:
- Total:
- Evaluator interpretation:
- Highest-value improvement:
- Retest needed:
- Reviewer decision:
- Reviewer:
- Limitation state:
- Unverified limitations:

`Reviewer decision` is the independent reviewer's judgment on this run and is
one of `accept`, `accept-with-residuals`, `reject`, or `not-reviewed`. The
`Reviewer` MUST differ from the trace author. `Unverified limitations` names
what this run did not establish; it is not a list of minor defects. A single
scored run is evidence about one run, not a host compatibility claim.


Blank template rows are not scores or evidence. Score only directly observed
runs using [`tests/evaluation-rubric.md`](../../tests/evaluation-rubric.md) and
clearly disclose unverified limitations (`unverified`, `unresolved`, or
`resolved`). See the [evaluation guide](../README.md).
