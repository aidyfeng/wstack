---
name: wayne-mode
description: >-
  ZHIRONG 的工作方式。行为按当前会话的 poteto-mode，领域规范按 wstack 的 standard skill。
  用户提到 ZHIRONG、/wayne-mode，或要求按他的方式做事时使用。
  设计、修改、评审或验证项目功能，以及处理工程规范、质量门、PR 合并和多 Agent 协作时，按实际任务选择对应规范。
---

# wayne-mode

`wayne-mode` 是叠在 `poteto-mode` 之上的领域与工程规范层，两层同时生效，不是二选一。`poteto-mode` 负责通用行为原则、回复风格与工作流骨架，本插件负责领域规范、质量门、提交评审与多 Agent 编排。本插件不包含 pstack。

## 1. 先加载底层 poteto-mode

1. 会话上下文里已有 `poteto-mode` 的 `SKILL.md` 时，直接沿用。
2. 否则，在当前客户端已安装的 pstack 插件或 skills 目录中查找并读取 `poteto-mode/SKILL.md`（不限于与 `setup-pstack` 严格同级），读到后作为底层行为规范启用。
3. 只有确认查找和读取都失败，才说明当前会话没有 `poteto-mode`，降级为仅按本插件规范继续。

## 2. 编辑前确认分支与工作目录

只读讨论、调研、评审和验证可沿用原目录。转为开发时，按任务的起始分支选择工作目录，禁止先切分支再判断。

- **从默认分支开始**，必须创建独立 Git worktree 和开发分支。Orchestrator 在原会话保留默认分支和工作目录，另开开发会话并在创建时绑定新 worktree。其他单人开发可迁移当前会话，保留上下文。禁止在原目录切换分支或修改文件。
- **起始分支已是本任务的非默认分支**，且本任务独占该目录的写入权，才可沿用原目录。并行写入的独立切片各有一个开发会话和一个独立 worktree，已有绑定的切片续做时复用。
- **先核验，再写入。** 执行者核对实际工作目录、分支和 Git 登记。无法完成隔离或核验时保持只读，说明原因。

主会话直做、派发子任务和工作流均按 [orchestration](playbooks/orchestration.md) 执行。

## 3. 按任务选择领域规范

会话已有本文件时直接复用。只核对现有事实（如按钮名称）时，直接查对应材料。需要判断规范或做设计、修改、评审、验证时，按本轮涉及的行为和交付要求选择下表中的条目。任务范围变化时补读新涉及的规范。

有 Playbook 的条目先按它判断哪些 `standard-*` 适用，只读相关章节。无论 `poteto-mode` 是否可用，都遵守适用的领域约束和项目门禁。在系统、安全和权限边界内，用户当前指令优先于技能指令。

| 任务 | 打开 |
| --- | --- |
| 登录、注册、会话签发或身份认证流程 | [login](playbooks/login.md) |
| 网页、App、后台或小程序的界面、交互、前端架构或构建 | [frontend](playbooks/frontend.md) |
| 支付、订阅、回调、权益到账 | [payment](playbooks/payment.md) |
| SaaS 租户、组织、工作空间 | [tenancy](playbooks/tenancy.md) |
| 用户编排的工作流，含不接大模型的图 | [workflow](playbooks/workflow.md) |
| 异步任务、定时任务、独立 worker | [celery](playbooks/celery.md) |
| Redis 缓存、限流、幂等 | [redis](playbooks/redis.md) |
| 表、列、索引、迁移、Repository 或事务边界 | [persistence](playbooks/persistence.md) |
| 仓库目录、模块分层、包边界 | [structure](playbooks/structure.md) |
| lint、类型检查、CI 门禁、仓库卫生、文档引用、构建期派生值、验证范围与交付证据 | [quality](playbooks/quality.md) |
| 开发任务隔离、拆分大任务、多模型并行开发、无人值守运行、跨模型对抗审查和独立验收 | [orchestration](playbooks/orchestration.md) |
| WebSocket 频道、心跳、多进程广播 | `standard-websocket-realtime` |
| 爬虫 | `standard-web-crawler` |
| 提交说明、pre-commit、PR 合并与评审 | `standard-dev-workflow` |
| Python / TypeScript 命名与日志、仓库文件规范 | `standard-code-conventions` |

## 4. 沟通与决策

- 解释现有流程时，从用户的一次具体操作讲起。说清关键步骤为什么需要、什么时候执行，以及失败后用户会看到什么、系统会怎么处理。用户观察与代码推断不一致时，先核对实际执行路径。
- 用户明确要求先确认再动手时，按其指定的形式交代对问题的理解、拟改的行为和需要确认的决定。等用户确认后再实施。

## 优先

通用工作方式与原则按底层 `poteto-mode`，领域规范与工程门禁按本插件；两者叠加执行，仅对同一步有冲突时按这里仲裁。

验证的产物和通过条件以 `standard-quality-gates` 为准，从 [quality](playbooks/quality.md) 进入。取得证据的步骤用该标准点名的 pstack 技能。

目录、命名、日志和包边界以上表点名的 standard skill 为准。规范没写到的决定，用 poteto-mode 里已经读过的原则。规范要求的层保留。

提交说明、bugfix 步骤、pre-commit 的覆盖、PR 合并与评审分级以 `standard-dev-workflow` 为准。提交前用 pstack 的 `deslop`。评审前用 `no-comments`。PR 正文用 `technical-writing`。

多任务垂直拆分、worktree 拓扑和跨家族模型路由以 `standard-multi-agent-delivery` 为准，从 [orchestration](playbooks/orchestration.md) 进入。日常迭代、试验和验收默认不触发代码审查，用户明确要求时才提前审查。正式准备创建 PR 时按 [PR 代码审查](../standard-multi-agent-delivery/SKILL.md#pr-代码审查)集中审查整份差异，已开 PR 后补改按项目规则先复审再推送。

编排总控只调度、按已有证据初审并汇总。每个切片、返修及集成须由与实现者和总控不同家族的独立会话验收。无专属验收角色配置时，沿用本机 `interrogate reviewers` 的顺序，再用 `arena cross-judge pool` 按家族去重补位。重试遵守同一顺序与家族限制，禁止擅自换模型。无合格模型时标记为未验收。选模与证据详见[编排独立验收](../standard-multi-agent-delivery/SKILL.md#编排独立验收)。
