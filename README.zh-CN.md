# LoopPilot

[English](README.md) | 简体中文

**让 AI 把活做完，把结果验明白。**

LoopPilot 是一个 Markdown Skill，指导 AI Agent 从目标出发，执行任务、检查结果，
再说明完成了什么、还有什么没解决。它直接使用 Agent 已有的计划和工具，无需另起运行服务。

- **持续推进：** 有用、有权执行的步骤还没做完，就继续行动。
- **拿出证据：** 用实际测试、文件或来源检查结果，再报告完成。
- **遇错调整：** 根据证据换办法；遇到真正的阻塞，就说明缺什么。

[试一试](#最小使用示例) · [安装](#安装与更新) ·
[工作方式](#循环如何推进) · [文档导航](#文档导航)

目前为开发候选版本，宿主兼容性仍是 `unverified`。[查看当前状态](#当前-rc-状态)。

## 最小使用示例

加载 Skill 后，给 Agent 一个任务，并写清楚怎样才算做完：

```text
使用 LoopPilot 修复这项构建问题。
运行构建和相关测试，再检查修改差异。
持续推进，直到检查通过，或遇到真正的阻塞或预算限制。
最后告诉我：改了什么、验证了什么、还有哪些缺口。
```

下面是预期流程示意，不是实际运行记录：

```text
检查失败原因 → 修改 → 运行检查
                       ↓
                  通过：报告证据
                  失败：诊断原因，调整下一步
                  阻塞：说明缺少的前置条件
```

在支持相应调用方式的宿主中，也可以使用 `/loop-pilot` 或 `$loop-pilot`。
受管理的 `/lp` 或 `$lp` 短别名读取同一份已安装 Skill。
详见[别名绑定](docs/installation.md#short-alias-binding)。

## 安装与更新

在完整、干净的 Git 源码检出目录中运行安装器，并指定目标位置。
下面使用 Codex 的 skills 目录；安装路径可用不代表宿主行为已经通过兼容性验收。

Windows：

```powershell
.\install.ps1 -Destination "$HOME\.codex\skills\loop-pilot"
```

macOS / Linux：

```bash
./install.sh --destination "$HOME/.codex/skills/loop-pilot"
```

安装器复制 Skill 和配套文件。使用 Skill 无需配置 Python 环境或后台服务。
也可以复制完整仓库，通过宿主自己的指令加载机制读取 [SKILL.md](SKILL.md)。

更新使用较新源码包中的 `update.ps1` / `update.sh`。卸载脚本只移除有安装记录、
未被修改的受管理文件；默认保留本地修改、无关文件和备份。

其他安装位置、目录自动检测、状态查询、归档安装及冲突处理，见[安装指南](docs/installation.md)。

## 它解决什么问题

LoopPilot 为常见的任务卡点提供明确的工作规则：

| 任务卡点 | Skill 要求 Agent 做什么 |
| --- | --- |
| 列完计划就停了 | 继续执行范围内有价值、已获授权的下一步 |
| 文件生成了，结果没检查 | 用可用证据核对实际结果是否满足要求 |
| 同一个失败动作反复重试 | 先诊断，再改变输入、方法或策略 |
| 一句“完成了”掩盖剩余问题 | 交代已完成内容、验证缺口和停止原因 |

这些是协议要求。Agent 是否遵循，取决于实际宿主、模型、工具和加载方式；
这张表不代表已测得的性能提升。

## 循环如何推进

每轮都应带来实际进展、新证据、新阻塞，或有依据的计划调整。
只有还存在有用且安全的下一步，Agent 才继续。

执行顺序：**目标与已有计划 → 行动 → 检查结果 → 继续、调整或报告。**

LoopPilot 复用宿主原生的 Goal、Plan、Todo、工具和任务状态。
新证据改变下一步选择时，更新已有计划，保持一份计划来源。

任务最终报告一个主要结果：

| 结果 | 含义 |
| --- | --- |
| **Completed** | 完整目标已满足，所需检查已实际观察 |
| **Partially Completed** | 已有有用成果，还有未完成或未验证的部分 |
| **Blocked** | 缺少前置条件，无法继续有用的工作 |
| **Budget Stop** | 达到资源限制，或继续投入已不值得其成本 |

## 什么时候启用

适用于有依赖步骤、需要检查结果的任务：

- **开发：** 排查失败、修复、运行相关检查、核对差异。
- **研究：** 对比来源、处理冲突、披露不确定性。
- **写作：** 按要求检查草稿，修补遗漏。
- **恢复：** 先核对保存的上下文与当前状态，再继续未完成的工作。

事实问答、单句改写、闲聊、纯头脑风暴和仅需建议的请求，不必启动执行循环。
即使为小任务显式调用，计划和状态记录也应保持适度。

可参考[开发](examples/coding-task.md)、[研究](examples/research-task.md)和
[写作](examples/writing-task.md)的说明性轨迹；它们不是实际执行证据。

## 怎样配合你的 Agent

有边界的小任务使用 Lightweight Mode。Full Loop 面向确有协作或恢复需求的工作。
风险决定审查和验证的深度，协作需求决定模式。

可选共享文件只保存紧凑的事实、证据、阻塞和恢复入口。接手 Agent 需要重新核对当前指令、
文件、工具与权限。交接提供上下文，每项重要操作仍需相应授权。

提交、推送、发布、部署、发送外部消息和破坏性操作，分别需要明确授权。
持续推进始终限于用户要求的范围。

<details>
<summary>进阶协议：委派、审查、恢复与交付</summary>

只有宿主支持任务分配时才考虑委派。Supervisor 对目标负责，Worker 遵守 Task Contract，
独立 Reviewer 审查交付，Integrator 合并通过审查的工作并验证父结果。

Task、Loop 和 Project Review 使用四轴：Spec、Standards、Implementation Quality、
Verification & Evidence。所有适用轴都必须通过；子任务获批后，还需集成与检查才能记为已纳入结果。

Full Loop 模板保持非活动状态，定义合约、Ledger、交付、返工、审查、Checkpoint 恢复和
Project Closure 的关系。这些协议不提供调度器、Agent 运行时、隔离服务或自动合并引擎。

- [模式与状态来源](docs/protocol-modes-and-state-sources.md)
- [委派与审查](docs/multi-agent-coordination.md)
- [Full Loop 合约与 Ledger](docs/full-loop-contracts-and-ledgers.md)
- [交付、审查与关闭](docs/full-loop-delivery-review-and-closure.md)
- [Checkpoint 与恢复](docs/full-loop-checkpoint-and-context-recovery.md)
- [Project Closure 与最终交付](docs/project-closure-and-final-delivery.md)
- [Skill 自进化](docs/skill-evolution.md)

</details>

## 正式发布状态（`v1.0.0`）

**LoopPilot `v1.0.0`** 现已作为轻量、无运行时依赖的开源 Skill 正式发布（74
个纯运行时受管文件），提供跨平台安装脚本（Windows PowerShell 5.1/7、macOS、
Linux）、确定性模式决策表、四轴 Review 纪律、Full Loop 契约/台账/恢复模板，
以及精简流畅的自动化 CI 验证。

- **CI 自动化验证：** 静态协议/链接/YAML/Mermaid 校验（`scripts/validate.py`）、
  核心单元测试套件，以及 Ubuntu、macOS 与 Windows（PowerShell 5.1 & 7）四平台原生
  安装/状态/更新/卸载生命周期验证。
- **已观察行为测试（Codex）：** 发布前的 Codex（`codex-cli 0.172.0`）受控实测
  验证了 Lightweight 显式/隐式激活与 Skill 协同能力（独立盲审 `31/33`–`33/33`）；
  Full Loop 长程多 Agent 治理效果仍受具体宿主与模型长程指令遵循稳定性影响，欢迎
  社区共同实测与持续改进。
- **未验证 / 欢迎社区反馈：** Claude Code、Codex、Gemini CLI、GitHub Copilot
  及其他宿主的广泛兼容性与生产可靠性。安装检查、静态测试和图表渲染验证的是打包与
  结构一致性，不代表普遍的宿主行为承诺。

LoopPilot 不附带独立运行时、计划器、内存服务、调度器或后台恢复服务，
也无法补上宿主本身没有的能力。

参见 [CHANGELOG.md](CHANGELOG.md)（发布说明）、[CONTRIBUTING.md](CONTRIBUTING.md)
（精简后的开源协作指南）和 [evaluations/README.md](evaluations/README.md)
（可选行为评估模板）。

## 文档导航

| 从这里开始 | 内容 |
| --- | --- |
| [SKILL.md](SKILL.md) | Agent 要遵循的核心指令 |
| [安装指南](docs/installation.md) | 安装、更新、状态、备份与卸载 |
| [安全与停止](docs/safety-and-stopping.md) | 授权、进展与停止条件 |
| [宿主能力](docs/host-capabilities.md) | 工具与持久状态如何影响使用 |
| [Skill 协同](docs/skill-collaboration.md) | 领域方法、同一计划、检查与授权 |
| [共享状态](.looppilot/README.md) / [AGENTS.md](AGENTS.md) | 连续工作记录与稳定仓库规则 |
| [验证说明](docs/validation.md) / [评估指南](evaluations/README.md) | 维护检查与行为证据 |
| [贡献指南](CONTRIBUTING.md) / [变更记录](CHANGELOG.md) | 参与要求与历史变化 |

[源码文档总索引](https://github.com/tutict/LoopPilot/blob/main/docs/README.md)和
[归档索引](https://github.com/tutict/LoopPilot/blob/main/docs/archive/README.md)
提供完整协议与历史资料入口；这两个索引不随安装器复制。

## 许可证

采用 [MIT License](LICENSE)。Copyright 2026 Tutict。
