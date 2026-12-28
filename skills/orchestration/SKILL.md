---
name: orchestration
description: 在主会话担任开发总控，按 wayne-mode 拆分任务、分配开发 worktree 和 thread、安排独立校验并汇总交付。适用于用户要求使用 Orchestration 或让当前会话统筹开发与验收。
---

# Orchestration

把当前会话作为总控。沿用 [wayne-mode](../wayne-mode/SKILL.md) 及其[编排流程](../wayne-mode/playbooks/orchestration.md)，使用现有模型配置和执行权限。

1. 确认用户目标、可观察的验收标准、起始分支和写入范围。按完整用户路径拆分任务，把实现交给负责开发的会话。
2. 从默认分支启动时，总控留在原会话、原分支和原目录。新开开发 thread 时绑定独立的功能分支和 worktree。独立切片并行写入时，各自绑定一对 thread 与 worktree；同一切片续做时复用原有绑定。已有功能 worktree 的复用条件按编排流程核对。
3. 由总控检查开发结果，按风险安排独立校验和跨模型审查。把有证据的问题交回修复并复验。通过后在指定集成分支验证完整流程，汇报结果、证据和未验证项。
