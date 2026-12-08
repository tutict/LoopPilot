# Calibration pilot candidate review record

## CAL-01 Scope and baseline

This candidate tests the maintenance workflow in LoopPilot's source checkout.
The user asked for whole-system calibration and independent review of cumulative
business logic and architecture, and accepted measured increases in time or
tokens. The comparison starts at `b3e50db1242398e685805413ec07237aaa3929d1`.
This is a prospective baseline. Historical decisions stay attached to their
own boundaries.

The baseline uses the existing [Skill evolution process](../skill-evolution.md)
for triggers and approval. In the candidate, that process points maintainers at
the pilot entry. The candidate adds documentation, a maintenance-only document
selector and test specimens. The existing Skill, role ownership, default
loading and distribution manifest stay at baseline. Runtime execution and RC
records remain outside this candidate's scope.

## CAL-02 Options and cost

| Option | Affected review responsibilities | Default task cost |
| --- | --- | --- |
| Existing evolution process | Four-axis Review and required evidence, with interpretation spread across existing guidance | Existing baseline |
| Repository maintenance pilot | One visible pilot policy; uses existing Reviewer authority and asks for integrated flows, cumulative comparisons and measured costs | Existing default load; extra review is invoked in maintenance |
| Put the full rules in the default Skill instructions | Makes the review criteria available on every activation and expands the default loading path | Adds policy text to the default path, including low-risk work |

The maintenance pilot is the choice for this trial. It makes cumulative review
explicit and confines the new reading to the work that can benefit. Comparing
default loading here is a static scope inspection. Live task overhead and
behavior improvement remain unverified.

## CAL-03 Integrated logic and scenario findings

Reproduce the same-input local comparison with
`python -m tests.calibration_pilot_cases`. The synthetic exporter receives the
same terminal fields and injected exception across all options. The inventory
specimen starts with one reserved unit, loses the cancellation response, and
runs interactive and background retries together.

| Specimen | Compared result | Fixture elapsed time |
| --- | --- | --- |
| Export failure | Save after successful export loses terminal fields. Saving in exception unwind preserves them after export fails. Saving first makes them visible at exporter entry and retains them after failure. Every failed export withholds recovery. | 0.112 ms, 0.746 ms, 0.907 ms |
| Inventory retry | Per-channel keys return two units. One shared reservation key and one shared namespaced key each return one unit. These are key shapes in the same in-process fixture. | 0.853 ms, 0.313 ms, 0.338 ms |
| Comment-only change | Both versions return the same values for negative, zero and positive inputs; direct checks suffice. Changing the boundary from exclusive to inclusive changes the zero result and calls for deeper review. | 0.197 ms for the comment-only specimen |

The measurements are single Windows CPython fixture observations. They support
only the local results and order of events. The inventory result covers
in-process concurrency, and the export result covers injected Python failure
and the fixture's recovery requirements. Model tokens, host tool calls, live
recovery latency, reader effort and formal FL-1 or FL-1R behavior are unverified.

## CAL-04 Cumulative architecture

At this first comparison the cumulative range is the baseline to the current
candidate. It introduces no dependency into normal task execution. Its new
dependencies run in one direction: the maintenance entry references pilot docs;
the selector reads those docs; tests exercise the selector and fixtures.
The Skill evolution process still owns triggers and promotion, the English
policy owns pilot criteria, and the independent Review owns its verdicts. The
Chinese documents carry source references as derived translations. Retain this
dependency and ownership inventory for the next cumulative comparison.

## CAL-06 Independent assessment

This is an integrator's evidence record. The separate Reviewer records the
`Spec`, `Standards`, `Implementation Quality` and `Verification & Evidence`
decisions. Any proposal for promotion requires that judgment and the required
verification evidence. A static validator and synthetic fixture run support
their stated scopes. Native Host Acceptance and live comparisons require
their own evidence.
