# LoopPilot

English | [简体中文](README.zh-CN.md)

**A zero-runtime Markdown Skill that helps AI coding agents finish multi-step work and verify their own results.**

Most AI agents write a great plan, edit a file, and declare victory before running checks — or get stuck repeating the same failing command. **LoopPilot** gives your agent a lightweight, disciplined execution loop using the tools and plan it already has. No daemon, no Python runtime, no external orchestrator.

- **Follow through:** keep taking useful, authorized steps instead of stopping after a plan.
- **Verify before claiming "done":** run real tests, inspect actual files/diffs, and report concrete evidence.
- **Adapt & stop honestly:** diagnose failures before retrying, and classify every finish clearly (`Completed`, `Partially Completed`, `Blocked`, or `Budget Stop`).
- **Respect boundaries:** keep commit, push, publish, deploy, and destructive actions strictly under your explicit approval.

[Quick Start](#quick-start) · [How It Works](#how-it-works) · [When to Use It](#when-to-use-it) · [Compatibility & Limits](#compatibility--limits) · [Docs](#documentation)

---

## Quick Start

### 1. Install the Skill

Clone this repository and run the installer for your agent's skills directory (requires only PowerShell or Bash — no Python needed for users):

**macOS / Linux:**

```bash
# For Codex
./install.sh --destination "$HOME/.codex/skills/loop-pilot"

# For Claude Code
./install.sh --destination "$HOME/.claude/skills/loop-pilot"
```

**Windows (PowerShell):**

```powershell
# For Codex
.\install.ps1 -Destination "$HOME\.codex\skills\loop-pilot"

# For Claude Code
.\install.ps1 -Destination "$HOME\.claude\skills\loop-pilot"
```

> Or simply copy the repository and load [`SKILL.md`](SKILL.md) with any agent that reads Markdown instructions. For updates, status checks, backups, and clean uninstalls, see the [Installation Guide](docs/installation.md).

### 2. Invoke It in a Task

Invoke `/loop-pilot`, `$loop-pilot`, or the shorter managed alias `/lp` / `$lp` (see [alias binding](docs/installation.md#short-alias-binding)), or let the agent load it automatically for multi-step work:

```text
Use $loop-pilot to fix the failing tests in this repo.
Inspect the root cause, make a minimal fix, run the full test suite, and review the diff.
Report what changed, what you actually verified, and any remaining gaps.
```

---

## Why LoopPilot?

| Common agent failure | What LoopPilot instructs the agent to do |
| --- | --- |
| Writes a plan and stops before doing the work | Continue executing useful, authorized steps until done or blocked |
| Claims "fixed" without running checks | Run falsifying checks on the final files and cite observed output |
| Loops blindly on the same failing command | Diagnose the error first and change the input, method, or strategy |
| Hides unfinished work behind "Done!" | Report completed work, verified evidence, remaining gaps, stop reason, and next step |
| Silently commits, pushes, or expands scope | Treat each consequential action as separately authorized |

---

## How It Works

LoopPilot plugs directly into your agent's native Goal, Plan, Todo, and tool loop — it never creates a competing planner.

```mermaid
flowchart LR
    GOAL["Goal & Native Plan"] --> ACT["Execute Next Useful Step"]
    ACT --> CHECK["Verify Actual Result"]
    CHECK -->|"More work / needs adjustment"| GOAL
    CHECK -->|"Verified or must stop"| REPORT["Honest Stop Report"]
```

Every iteration must produce real progress, new evidence, a clear blocker, or a justified plan update. When the run ends, the agent picks one primary stop status:

- **`Completed`** — All requested deliverables exist and required checks passed on the final state.
- **`Partially Completed`** — Useful progress was made, with unfinished or unverified parts explicitly listed.
- **`Blocked`** — A missing prerequisite, dependency, or approval prevents safe progress.
- **`Budget Stop`** — A resource limit or diminishing return ends the run before completion.

---

## When to Use It

LoopPilot scales to the size of the job and works across coding and **multi-step non-coding** tasks:

- **Coding & debugging:** reproduce a failure, implement a minimal fix, verify tests and diffs, and clean up.
- **Research & analysis:** gather primary sources, reconcile conflicting facts, and separate observed evidence from assumptions.
- **Technical writing & editing:** check a draft against every requirement in the brief and verify final files directly.
- **Multi-session recovery:** inspect saved checkpoints and current workspace reality before resuming unfinished work.
- **Skill collaboration:** combine LoopPilot with domain skills (such as TDD, design, or editing) under one unified plan — see [Working with Other Skills](docs/skill-collaboration.md).

Skip LoopPilot for simple Q&A, one-line edits, casual chat, or advice-only requests.

### Two Proportional Modes

| Mode | Best for | Overhead |
| --- | --- | --- |
| **Lightweight** (default) | Single-owner, bounded tasks (most everyday work) | Minimal — uses your agent's native plan with no extra ceremony |
| **Full Loop** | Large multi-phase work requiring contracts, ledgers, independent review, or cross-session checkpoints | Structured — uses inactive templates under [`.looppilot/`](.looppilot/README.md) |

<details>
<summary><strong>Advanced protocol details: delegation, four-axis review, recovery, and closure</strong></summary>

When a host supports subagents or multi-agent delegation:

- **Clear roles:** one Supervisor owns the goal, Workers execute scoped Task Contracts, independent Reviewers judge deliverables, and an Integrator merges approved work and runs parent checks.
- **Four-axis Review:** every Task, Loop, and Project Review checks `Spec`, `Standards`, `Implementation Quality`, and `Verification & Evidence`. All applicable axes must pass.
- **Safe handoffs:** optional shared files store compact facts, blockers, and a single Resume Point — never private chain-of-thought or secrets. Receiving agents always re-verify current files and permissions.

Deep-dive references:

- [Mode selection & escalation](docs/mode-selection-and-escalation.md)
- [Protocol modes & state sources](docs/protocol-modes-and-state-sources.md)
- [Multi-agent coordination & review](docs/multi-agent-coordination.md)
- [Full Loop contracts & ledgers](docs/full-loop-contracts-and-ledgers.md)
- [Delivery, review, rework & closure](docs/full-loop-delivery-review-and-closure.md)
- [Checkpoint & context recovery](docs/full-loop-checkpoint-and-context-recovery.md)
- [Project closure & final delivery](docs/project-closure-and-final-delivery.md)
- [Skill evolution](docs/skill-evolution.md)

</details>

---

## Compatibility & Limits

LoopPilot **`v1.3.1`** ships as 79 pure-runtime files (`SKILL.md` kept concise at `1,858` words) with zero runtime dependencies. Please keep these honest boundaries in mind:

- **Instructions, not magic:** LoopPilot is a Markdown Skill, not a runtime engine, scheduler, or sandbox. It guides agent behavior through your host's existing capabilities and cannot add tools your host lacks.
- **Verified by CI:** static protocol, YAML, link, and Mermaid checks (`scripts/validate.py`), core unit tests, and automated install/status/update/uninstall tests on Ubuntu, macOS, and Windows (PowerShell 5.1 & 7).
- **Observed behavior & open feedback:** bounded matched-pair trials on Claude Code (`2.1.353`, `gemini-4-neon-cc-format[1m]`) and Codex CLI (`0.177.4`, `gpt-6.1-sol`) — building on `v1.1.0`/`v1.2.0` and pre-release `codex-cli 0.172.0` trials — showed no extra Full Loop doc loads or spurious governance files on simple docs tasks (`Pair-4`), exact user-scoped partial governance subsets (`Pair-9`), early vertical-slice detection of compositional bugs (`Pair-10`), and improved cross-session root `CHECKPOINT.md` persistence & resume (`Pair-11`). Report wall-clock duration, tool calls, and structural ceremony separately: small-sample matched pairs are descriptive only and do not explain timing variance or prove universal host behavior. Long-horizon multi-agent governance still depends heavily on host and model capability, and broader compatibility across Claude Code, Codex, Gemini CLI, GitHub Copilot, and other hosts remains open to community testing.

---

## Documentation

| Guide | Purpose |
| --- | --- |
| [`SKILL.md`](SKILL.md) | Core instructions loaded by your agent |
| [Installation](docs/installation.md) | Install, update, status, backup, uninstall, and `/lp` alias |
| [Diagnosis & Verification Methods](docs/diagnosis-and-verification-methods.md) | Root-cause diagnosis, conditional red-green testing, reuse-first design, and impact-scope review |
| [Architecture Evolution & ADRs](docs/architecture-evolution-and-anti-decay.md) | Project doc ingestion, Doc-vs-Code drift alignment, Global-Optimum Gate, anti-decay audit, and multi-turn ADRs |
| [Full Loop Quickstart](docs/full-loop-quickstart.md) | Minimal template subsets, critical-path Task DAG scheduling, early vertical-slice integration, and validation pre-flight |
| [Safety & Stopping](docs/safety-and-stopping.md) | Authorization boundaries and stop classifications |
| [Skill Collaboration](docs/skill-collaboration.md) | Using LoopPilot alongside domain skills |
| [Host Capabilities](docs/host-capabilities.md) | How tool and persistence support shape execution |
| [Illustrative Examples](examples/coding-task.md) | Walkthroughs for [coding](examples/coding-task.md), [research](examples/research-task.md), [writing](examples/writing-task.md), and [Full Loop](examples/full-loop-walkthrough.md) |
| [Shared State](.looppilot/README.md) & [`AGENTS.md`](AGENTS.md) | Continuity templates and repository rules |
| [Validation](docs/validation.md) & [Evaluations](evaluations/README.md) | Local checks, optional templates, and repository-only cross-host harness |
| [Contributing](CONTRIBUTING.md) & [Changelog](CHANGELOG.md) | Streamlined open-source contribution guide and release notes |

Source-repository indexes (not copied into installed packages): [Documentation Index](https://github.com/tutict/LoopPilot/blob/main/docs/README.md) · [Historical Archive](https://github.com/tutict/LoopPilot/blob/main/docs/archive/README.md)

## License

[MIT License](LICENSE). Copyright 2026 Tutict.
