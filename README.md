# LoopPilot

English | [简体中文](README.zh-CN.md)

**Give your AI agent a task. Get back a result it has checked.**

LoopPilot is a Markdown Skill that guides an AI agent to carry a task through
planning, action, verification, and an honest stop. It uses the agent's existing
tools and plan, with no separate runtime to run.

- **Follow through:** keep working while useful, authorized steps remain.
- **Check the result:** use actual tests, files, or sources before claiming success.
- **Handle setbacks:** change course when evidence warrants it, and explain real blockers.

[Try it](#try-it) · [Install](#install-or-copy) ·
[How it works](#how-it-works) · [Documentation](#repository-guide)

Development candidate: host compatibility remains `unverified`.
[See the current status](#current-rc-status).

## Try It

Once the Skill is loaded, give your agent a task with a clear finish line:

```text
Use LoopPilot to fix this build failure.
Run the build and relevant tests, then inspect the diff.
Continue until the checks pass or a real blocker or budget limit is reached.
Report what changed, what you verified, and any remaining gaps.
```

The intended flow is simple. This is an illustration, not a recorded run:

```text
Inspect the failure → make a fix → run the checks
                                      ↓
                          Pass: report the evidence
                          Fail: diagnose and change the next step
                          Blocked: name the missing prerequisite
```

You can also name `/loop-pilot` or `$loop-pilot` where your host supports that
invocation. The managed `/lp` or `$lp` shortcut loads the same installed Skill.
See [alias binding](docs/installation.md#short-alias-binding).

## Install or Copy

From a complete, clean Git checkout, run the installer with an explicit destination.
These examples use a Codex skills directory; an installation path does not prove
host compatibility.

Windows:

```powershell
.\install.ps1 -Destination "$HOME\.codex\skills\loop-pilot"
```

macOS / Linux:

```bash
./install.sh --destination "$HOME/.codex/skills/loop-pilot"
```

The installer copies the Skill and its supporting files. Skill users need no
Python environment or background service. You can also copy the repository and
expose [SKILL.md](SKILL.md) through your host's instruction-loading mechanism.

Use `update.ps1` / `update.sh` from a newer source package to update an installation.
The uninstall scripts remove only recorded, unmodified managed files; local edits,
unrelated files, and backups are preserved by default.

For other destinations, automatic directory detection, status checks, archive
installation, and conflict handling, see the [installation guide](docs/installation.md).

## What Changes

LoopPilot gives the agent concrete rules for familiar task failures:

| Task friction | What the Skill asks the agent to do |
| --- | --- |
| A plan is written, but the task stops there | Take the next useful action within scope and authorization |
| Files are generated, but the result is unchecked | Verify against the requested outcome using available evidence |
| The same failed action keeps repeating | Diagnose the failure and change the input, method, or strategy |
| “Done” hides unfinished work | Name completed work, verification gaps, and the reason for stopping |

These are protocol requirements. Whether an agent follows them depends on its host,
model, tools, and loading mode; the table is not a measured performance claim.

## How It Works

Each iteration must add progress, evidence, a blocker, or a justified plan change.
The agent continues only while another useful, safe step remains.

```mermaid
flowchart LR
    GOAL["Goal + existing plan"] --> ACT["Take the next useful step"]
    ACT --> CHECK["Check the actual result"]
    CHECK -->|More useful work| GOAL
    CHECK -->|Finished or must stop| REPORT["Report evidence + gaps"]
```

This diagram describes behavior, not an executable API. LoopPilot reuses the host's
Goal, Plan, Todo, tools, and task state. It keeps one plan, updating it when new
evidence changes the next step.

Every run reports one primary outcome:

| Outcome | Meaning |
| --- | --- |
| **Completed** | The full goal is met and the required checks were observed |
| **Partially Completed** | Useful work exists, with known unfinished or unverified parts |
| **Blocked** | A missing prerequisite prevents further useful work |
| **Budget Stop** | A resource limit or diminishing return ends the run |

## When to Use It

Use it for tasks with dependent steps and a result worth checking:

- **Coding:** diagnose a failure, fix it, run relevant checks, inspect the diff.
- **Research:** compare sources, resolve conflicts, disclose uncertainty.
- **Writing:** check a draft against its brief and revise missed requirements.
- **Recovery:** inspect saved context and current state before continuing unfinished work.

Checked multi-step non-coding work belongs here too. Simple factual answers,
one-sentence rewrites, casual conversation, and advice-only requests do not need
an execution loop. Explicit invocation still keeps the process proportional.

See the illustrative [coding](examples/coding-task.md),
[research](examples/research-task.md), and [writing](examples/writing-task.md) traces.

## Working with Your Agent

LoopPilot can be combined with another available Skill in the same task: the domain
Skill supplies its method, while LoopPilot carries execution, verification, and
stopping through the existing Plan. Keep both Skills' applicable checks and current
authority boundaries. This is intended behavior; interoperability remains unverified.
See [working with other Skills](docs/skill-collaboration.md).

Small, bounded tasks use Lightweight Mode. Full Loop is a documented protocol for
work with real coordination or recovery needs. Product risk sets the depth of review
and verification; coordination needs determine the mode.

Optional shared files hold compact facts, evidence, blockers, and a resume point.
A receiving agent rechecks current instructions, files, tools, and permissions.
A handoff carries context; each consequential action still needs its own authority.

Commit, push, publish, deploy, external messaging, and destructive operations each
require explicit authorization. Useful persistence stays within the user's scope.

<details>
<summary>Protocol details: delegation, review, recovery, and closure</summary>

When the host supports delegation, one Supervisor owns the goal, Workers stay within
scoped Task Contracts, independent Reviewers judge submissions, and an Integrator
combines approved work and runs parent checks.

Task, Loop, and Project Review use four axes: Spec, Standards, Implementation Quality,
and Verification & Evidence. Every applicable axis must pass. An approved subtask
becomes integrated only after combination and integration checks.

Full Loop templates remain inactive. They define contracts, Ledgers, delivery, rework,
review, Checkpoint recovery, and Project Closure. They supply no scheduler, Agent
runtime, isolation service, or automatic merge engine.

- [Mode selection and state sources](docs/protocol-modes-and-state-sources.md)
- [Delegation and review](docs/multi-agent-coordination.md)
- [Full Loop contracts and Ledgers](docs/full-loop-contracts-and-ledgers.md)
- [Delivery, review, and closure](docs/full-loop-delivery-review-and-closure.md)
- [Checkpoint and recovery](docs/full-loop-checkpoint-and-context-recovery.md)
- [Project Closure and final delivery](docs/project-closure-and-final-delivery.md)
- [Skill evolution](docs/skill-evolution.md)

</details>

## Release Status (`v1.0.0`)

**LoopPilot `v1.0.0`** ships as a lightweight, runtime-free open-source Skill
(74 pure-runtime managed files) with cross-platform installers (Windows
PowerShell 5.1/7, macOS, Linux), deterministic mode selection, four-axis review
discipline, Full Loop contracts/ledgers/recovery templates, and fast automated
CI validation.

- **Verified by CI:** static protocol/link/YAML/Mermaid checks (`scripts/validate.py`),
  full repository unit tests, and native install/status/update/uninstall
  lifecycle checks across Ubuntu, macOS, and Windows (PowerShell 5.1 & 7).
- **Observed behavioral testing (Codex):** pre-release bounded trials on Codex
  (`codex-cli 0.172.0`) demonstrated strong Lightweight explicit/implicit
  activation and Skill collaboration (`31/33`–`33/33` on independent blind
  reviews); Full Loop multi-agent governance remains sensitive to host/model
  long-horizon instruction following and is actively open to community testing
  and refinement.
- **Unverified / Community-tested:** broad host compatibility across Claude Code,
  Codex, Gemini CLI, GitHub Copilot, and other hosts, as well as general
  production reliability. Installation checks and static tests verify packaging
  and structure, not universal host behavior.

LoopPilot provides no independent runtime, planner, memory service, scheduler,
or background recovery. It cannot add capabilities that the host lacks.

See [CHANGELOG.md](CHANGELOG.md) for release notes, [CONTRIBUTING.md](CONTRIBUTING.md)
for the streamlined open-source contribution workflow, and
[evaluations/README.md](evaluations/README.md) for optional behavioral
evaluation templates.

## Repository Guide

| Start here | What you will find |
| --- | --- |
| [SKILL.md](SKILL.md) | The instructions the agent follows |
| [Installation](docs/installation.md) | Install, update, status, backup, and uninstall |
| [Safety and stopping](docs/safety-and-stopping.md) | Authority, progress, and stop conditions |
| [Host capabilities](docs/host-capabilities.md) | How available tools and persistence affect use |
| [Skill collaboration](docs/skill-collaboration.md) | Domain methods, one Plan, checks, and authority |
| [Shared state](.looppilot/README.md) / [AGENTS.md](AGENTS.md) | Continuity files and stable repository rules |
| [Validation](docs/validation.md) / [Evaluations](evaluations/README.md) | Maintenance checks and behavior evidence |
| [Contributing](CONTRIBUTING.md) / [Changelog](CHANGELOG.md) | Contribution requirements and changes |

The source-only [documentation index](https://github.com/tutict/LoopPilot/blob/main/docs/README.md)
and [archive index](https://github.com/tutict/LoopPilot/blob/main/docs/archive/README.md)
link the full protocol and historical material. These indexes are not installed.

## License

[MIT License](LICENSE). Copyright 2026 Tutict.
