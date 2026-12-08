# Loop Closure TEMPLATE

Template Status: inactive

## Identity

- Loop ID: none
- Title: none
- Closure ID: none
- Supervisor: none
- Integrator: none
- Prepared: YYYY-MM-DD
- Closure Status: inactive

Allowed Closure Status values are `inactive`, `draft`, `ready-for-acceptance`,
`accepted`, `blocked`, and `superseded`.

## Objective Outcome

- None.

## Included Changes Delivered

- None.

## Excluded Changes Preserved

- None.

## Completed Tasks

- None.

## Integrated Boundary

- Integration Record: none
- Diff or artifact boundary: none
- Build result: not-run
- Integration test result: not-run
- Skipped verification: none

## Review Summary

- Review Schema Version: 2

### Spec Review

- Result: not-evaluated
- Reports: none
- Limitations: none

### Standards Review

- Result: not-evaluated
- Reports: none
- Limitations: none

### Implementation Quality Review

- Result: not-evaluated
- Reports: none
- Evidence: none
- Applicability evidence: none
- Limitations: none

### Verification & Evidence Review

- Result: not-evaluated
- Reports: none
- Evidence: none
- Applicability evidence: none
- Limitations: none

### Conditional Reviews

- None.

## Lifecycle Consistency

- Assertion snapshot: none
- Deterministic validation: `python scripts/validate.py`
- Semantic projection review: not-evaluated
- Open consistency findings: none
- Snapshot Git boundary: none

| Assertion | Authority | Projection | Expected | Observed | Consistent |
|---|---|---|---|---|---|
| None | none | authoritative-only | none | none | no |

This finite snapshot covers current Closure facts and material declared projections.
Use one row for each distinct Assertion/Projection pair, retaining one
canonical authority and checking every copied value. Repeating a pair is
invalid. Projection paths are relative to `.looppilot/`; Authority cells use
canonical labels, including `INTEGRATION-RECORD.md` and `REVIEW-REPORT.md`,
with links to the actual owning reports nearby.
For an operator-mediated comparison, record its actual public
`python scripts/validate.py` route without authorizing another native command.
It is an existing Closure check, not a new Barrier, Ledger, status, or acceptance
layer. Exact values are deterministic; semantic contradictions remain Reviewer
judgment.

## Finding Disposition

| Finding | Severity | Final Status | Decision | Evidence |
|---|---|---|---|---|
| None | none | none | none | none |

## Acceptance

### Functional Acceptance

- [ ] None.

### Engineering Acceptance

- [ ] None.

### Delivery Acceptance

- [ ] None.

## Barrier Summary

- Contract Barrier: not-evaluated
- Implementation Barrier: not-evaluated
- Integration Barrier: not-evaluated
- Review Barrier: not-evaluated
- Closure Barrier: not-evaluated

## Residual Risks

- None.

## Deferred Work

- None.

## Commit Result

- Commit required: no
- Commit authorized: no
- Commit result: not-created-not-required
- Commit reference: none
- Push authorized: no
- Push result: not-pushed-not-authorized

## Checkpoint Relationship

- Checkpoint required: no
- Checkpoint status: not-created-not-required
- Checkpoint reference: none
- Recovery readiness: no

## Next Loop Inputs

- None.

## Workspace State

- Working tree: not-inspected
- Temporary files: not-inspected
- Uncommitted changes: not-inspected
- Recovery notes: none

## Closure Decision

- Decision: not-evaluated
- Decision by: none
- Decision evidence: none

## Honesty Boundary

This Closure must disclose unresolved Findings and skipped verification. It must
not claim recovery readiness without a valid `CHECKPOINT.md`, claim a Commit that
was not created or authorized, or hide unresolved Findings. `accepted` is only a
Closure decision; it does not set Loop status to `closed` or produce `[x]`.
`LOOP-MAP.md` remains the only authoritative Loop status source and may record
`closed` only after the Closure Barrier passes.
