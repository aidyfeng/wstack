---
name: standard-dev-workflow
description: >
  写 Conventional Commits、确认根因后修 bug、核对 pre-commit 的 files 覆盖、配置 PR 模板与合并脚本、写评审结论或给评审意见分级时使用。
---

# 开发协作流程

## 提交信息

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

| type | 用于 |
|---|---|
| `feat` | 新功能 |
| `fix` | 修复缺陷 |
| `refactor` | 重构，不改变外部行为 |
| `perf` | 性能优化 |
| `test` | 增改测试 |
| `docs` | 文档 |
| `style` | 格式，不影响逻辑 |
| `build` | 构建系统 / 依赖 |
| `ci` | CI 配置 |
| `chore` | 杂项 |

`type` 小写，冒号后加一个空格。`scope` 可选，括号包住变更范围。`description` 用祈使语气、首字母小写、结尾不加句号。

body 与 description 空一行，写动机和上下文，不复述 diff。破坏性变更在 footer 写 `BREAKING CHANGE: <description>`，或在 type 后加 `!`。

```
feat(knowledge): add vector search for documents
fix: resolve token refresh race condition

refactor(auth)!: migrate session storage backend

BREAKING CHANGE: 旧的会话记录在升级后失效，用户需重新登录
```

## 合并与评审流程

**合并入口。** 每个仓库只设一个合并脚本（如 `scripts/merge_pr.py`），人和 agent 都不手动合并。脚本按以下步骤执行：

1. 固定当前 `main` 快照，检查 PR 是否已包含该快照。若落后，在临时 worktree 中 rebase 到该快照，用 `--force-with-lease=<ref>:<sha>` 推回 PR 分支。
2. 等待当前 PR head 的 Quality 成功，再用 `--match-head-commit` 指定该 head 合并。等待期间若 `main` 前进，从第一步重来，最多重试 3 次。
3. 发生冲突、重试耗尽或他人推送了新的 PR head 时，立即中止并退回 builder。

**提交信息。** squash 默认取 PR 标题和正文（仓库设置 `PR_TITLE` 和 `PR_BODY`）。合并脚本不传 `--subject` 或 `--body`。PR 标题格式由统一质量入口校验。

**一个 PR 一个 verifier。** 派发时指定 verifier，从首次评审到合并不换人。verifier 只能通过合并脚本将无冲突的 rebase 结果推回该 PR 分支，不手写代码，不推其他提交。评审通过后确需补改时，builder 集中修复，按项目规则先对待推送版本复审，通过且获用户授权后再推送。

**评审结论。** 首行写 `Verdict: PASS head=<完整 sha>` 或 `Verdict: CHANGES head=<完整 sha>`，再写分级意见和说明。更正时另发一条 Verdict，以最后一条为准。rebase 后用 `git range-diff` 比对补丁，无实质差异可沿用结论，否则重新评审。

**PR 模板。** 只保留不随提交变化的字段，不手填 head 和 Quality run。用 `gh pr checks` 查看 Quality 结果，用 `git range-diff` 核对提交变化。

**规则变更。** 一次只改一个流程变量，在仓库脚本和对照表里维护规则，不写进 agent 人设。变更时提供迁移办法：宽限期内检查同时接受新旧产物，报错写明要撤掉哪个提交、用什么命令。在途 PR 清零后再收紧检查。

## Bugfix

1. 理解现象，核实根因。能复现时先复现。
2. 评估方案、副作用和本次授权范围。关键事实缺失时先询问。
3. 按 [orchestration playbook](../wayne-mode/playbooks/orchestration.md) 核对当前分支并选择开发目录，再在授权范围内修改。项目明确要求额外批准时遵守该约定。
4. 按改动范围验证，并报告结果。

验证范围、执行时机和行为证据按 [quality playbook](../wayne-mode/playbooks/quality.md)。已有测试契约随行为变化更新；测试原则及 pstack 可用性按 [standard-quality-gates](../standard-quality-gates/SKILL.md)。

## 提交前门禁

本地 pre-commit 通常包含：

| 类别 | 工具 |
|---|---|
| Python | lint（带 `--fix`）、format、静态类型检查 |
| TypeScript | ESLint（带 `--fix`）、`tsc --noEmit`、Prettier |
| 通用 | 行尾空白、文件末尾换行、YAML 语法、大文件拦截 |

```bash
pre-commit run --all-files      # 手动全量
git commit -m "..."             # 自动触发
```

让代码通过现有钩子。改钩子配置把检查放行，放行的往往是该留的那条规则。

两个缺口都不会提示：

`files` 正则常常只写了最初那个目录。后来加的前端或子包一个钩子都不触发。

钩子通常只跑 lint、format、类型检查，不跑测试。

提交前看配置里的 `files` 覆盖了哪些路径。覆盖外的改动手动跑对应的 lint、format 和类型检查。pre-commit 全绿只证明执行过的静态检查通过；行为与构建验证按 quality playbook。

## 代码评审

日常开发、切片交付、返修和集成由负责人自测。默认在准备创建 PR 时，按[PR 代码审查](../standard-multi-agent-delivery/SKILL.md#pr-代码审查)对最终完整差异评估风险。编排任务由同一评审会话完成[编排独立验收](../standard-multi-agent-delivery/SKILL.md#编排独立验收)和代码审查。集中返修后统一复审，只复验受影响的部分。项目规定更严格或用户明确要求提前评审时，按指定时间和范围执行。

**设计与架构** —— 是否符合整体架构，职责是否单一，有没有不必要的依赖或循环依赖，有没有可复用的现有代码，有没有过度设计。

涉及 DDD 后端时按 `standard-fastapi-ddd-backend` 逐项核对，建表与迁移时按 `standard-sqlalchemy-persistence` 逐项核对。业务功能测试通过不代替这两份技能里的检查。

**代码质量** —— 命名是否准确，函数是否过长，有没有 copy-paste，异常处理和错误信息是否有意义，空值和边界输入有没有处理。

**安全性** —— 输入是否验证和清理，查询是否参数化，输出是否转义，有没有硬编码密钥，日志是否泄露敏感数据，访问控制是否到位。细则见 `standard-api-security-baseline`。

**性能** —— 复杂度是否合理，有没有 N+1，索引用得对不对，连接和文件句柄是否释放，缓存失效是否正确，并发下有没有竞态。

**文档与注释** —— 复杂逻辑有没有解释原因。注释写为什么。PR 描述写清变更内容和原因。

### 反馈分级

| 级别 | 含义 | 处理 |
|---|---|---|
| `[Blocker]` | 必须修复才能合入 | 必须改 |
| `[Major]` | 强烈建议修复 | 应该改，除非有充分理由 |
| `[Minor]` | 可改进 | 可选 |
| `[Question]` | 需要作者解释 | 需回复 |
| `[Nit]` | 写得好的地方 | 无需处理 |

每条意见标级别。不标级别时，作者会把意见当成同等重量。

多子任务拆分、多模型并行开发或跨模型对抗审查的拓扑、模型路由、实证门槛与 2 轮熔断见 [standard-multi-agent-delivery](../standard-multi-agent-delivery/SKILL.md)，并沿用上面的反馈分级。

## 自查

开发者按改动范围自查及验证。代码审查的派发时机按上面的评审规则执行。

1. `pre-commit run --all-files`，修完报出的问题。
2. 按上面的清单过一遍变更。
3. 给出问题与改进建议。
4. 修完再扫，直到没有问题。
5. 按 quality playbook 完成所需验证，报告实际证据与未验证项。
6. 获用户明确授权后按提交信息规范提交。推送和创建 PR 也须用户明确授权。
