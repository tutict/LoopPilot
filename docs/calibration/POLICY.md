# LoopPilot calibration policy

This policy applies to the LoopPilot maintenance pilot. The existing
[Skill evolution process](../skill-evolution.md) governs candidate triggers,
private signals and promotion authority. Load this policy when preparing or
reviewing a pilot candidate. Normal task execution follows the existing load profile.

## CAL-01 Candidate and baseline

Record the user goal, candidate scope, starting Git commit and reviewed file
identities. Review both the latest change and the cumulative difference from
the last independently reviewed baseline for the affected flows or
responsibilities. The first candidate records a prospective baseline with its
evidence coverage. Record unrelated pre-existing issues separately. Move an
accepted baseline only after the applicable Review has passed and the user has
authorized promotion. Keep the evidence reference for every baseline.

## CAL-02 Options and cost

For each material change, record the affected business flows, architecture
boundaries, runtime or protocol costs, preservation requirements and evidence.
For a core business rule, cross-module responsibility or default execution
change, compare the current behavior, the candidate and at least one feasible
alternative under the same relevant workload and constraints. Document why the
selected option serves the system best among the options examined. A justified
runtime or context cost increase is eligible when the measured benefit and
remaining tradeoffs are clear. Keep a low-risk change in the existing review
with the impact and direct check recorded.

## CAL-03 Business logic

In Spec Review, trace the affected end-to-end flows in the integrated
candidate. Cite the sources for the goal, actors and permissions, valid state
transitions, and business invariants. Check how earlier changes and this
candidate interact. Exercise the normal flow and the applicable failure, retry,
concurrency and recovery paths. Inspect the final business state and side
effects. Record any material ambiguity that prevents a verifiable judgment.

## CAL-04 Architecture and performance

In Implementation Quality Review, inspect cumulative changes to dependency
cycles, responsibility duplication, authoritative sources, cross-module change
spread and temporary exceptions. Cite a concrete boundary violation or
observable trend rather than assigning a universal decay score. For a claimed
performance or coordination effect, compare end-to-end duration, token usage,
tool calls and recovery cost under comparable inputs. Report unavailable
measurements as unverified. Treat business and authority invariants as individual
requirements, regardless of any aggregate improvement.

## CAL-05 Evidence and stopping

In Verification & Evidence Review, bind observations to the integrated
candidate and identify the command or evidence reference. Record required gaps
with their scope, reason and uncertainty. For the Full Loop fault scenario,
declare the single-run budget and progress stop conditions before starting.
Preserve the observed process exit and timeout state before exporting results.
Keep an unknown terminal field unknown. Allow recovery only after qualified
earlier and final evidence, independent Closure approval, a verified Checkpoint
and recovery preflight. Distinguish runner incidents from protocol findings.

## CAL-06 Independent Review and promotion

The independent Reviewer records Spec, Standards, Implementation Quality and
Verification & Evidence decisions using the
[existing coordination rules](../multi-agent-coordination.md#reviewer).
Standards covers authority and protocol constraints. Preserve the original
reviewer's judgment and route material findings to scoped correction and
reverification. Before proposing promotion, run the candidate's focal
scenarios, full suite, repository and Skill validators, applicable CI and
`git diff --check`. Present the results, comparison limits and residual costs
for explicit user approval. Update the installed Skill only through the
existing promotion process.
