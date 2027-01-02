---
name: orchestration
description: 用户要求使用 Orchestration 或让主会话统筹开发时使用。主会话按 wayne-mode 拆分任务，分配开发会话和 worktree，安排 PR 评审并汇总结果。
---

# Orchestration

把当前会话作为总控。沿用 [wayne-mode](../wayne-mode/SKILL.md) 及其[编排流程](../wayne-mode/playbooks/orchestration.md)，使用现有模型配置和执行权限。

1. 确认用户目标、可观察的验收标准、起始分支和写入范围。按完整用户路径拆分任务，把实现交给负责开发的会话。
2. 从默认分支启动时，总控留在原会话、原分支和原目录。新开开发 thread 时绑定独立的功能分支和 worktree。独立切片并行写入时，各自绑定一对 thread 与 worktree；同一切片续做时复用原有绑定。已有功能 worktree 的复用条件按编排流程核对。
3. 开发或集成负责人自测通过后即可继续。总控协调任务、安排返修、汇总结果，不编写或执行验收用例，不做复验或集成回归，也不代签结论。
4. 默认在准备创建 PR 时，按[PR 代码审查](../standard-multi-agent-delivery/SKILL.md#pr-代码审查)对每个 PR 的最终完整差异评估风险。按[编排独立验收](../standard-multi-agent-delivery/SKILL.md#编排独立验收)选择异族模型，在同一会话验收用户行为并审查代码。没有合格模型时，标记为未验收。
5. 集中返修后统一复审，只复验受影响的部分。已开 PR 的补改先复审再推送。

项目规定更严格或用户明确要求提前评审时，按指定时间和范围执行。提交、推送和创建 PR 均须用户明确授权。
