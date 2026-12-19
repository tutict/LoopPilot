# Environment

- Evaluation ID:
- Scenario ID:
- Date and time:
- Host:
- Host version:
- Model:
- LoopPilot commit:
- Skill loading mode:
- Task fixture:
- Available tools and state:
- Granted authority:
- Material environment constraints:
- Limitation state:
- Unverified limitations:
- RC version:
- Successor ID:
- Reference designation ID:
- Reference designation record:
- Reference Host:
- Configured model:
- Configured provider:
- Configured endpoint:
- Host version identity evidence:
- Provider identity evidence:
- Endpoint identity evidence:
- Model identity evidence:
- Identity basis:
- Configuration identity evidence:
- Upstream identity limitations:

`Scenario ID` references the numbered scenario in
[`tests/scenarios.md`](../../tests/scenarios.md) or the named fixture the run
exercises, so a later reader can reproduce the same case. `Unverified
limitations` names what this environment could not establish, such as an
unavailable tool, an unobservable host feature, or a state the evaluator could
not inspect.

`Limitation state` and `Unverified limitations` disclose what the recorded
environment did or did not establish (`unverified`, `unresolved`, or `resolved`).
See the [evaluation guide](../README.md).

The RC fields apply only to successor-bound runs. New version-3 receipts use
`Identity basis: host-configuration`: Model and configured labels identify the
declared environment; actual upstream model/provider/endpoint may be unknown.
Preserve hash-bound host-version and configuration captures. For an unknown upstream
field, write `not observed` in its identity-evidence projection and disclose the
limitation. Unknown upstream identity alone never blocks formal acceptance. Any
known upstream value must cite its actual observation event. Old version-2 receipts
keep their original observation contract and are not retrofitted.
