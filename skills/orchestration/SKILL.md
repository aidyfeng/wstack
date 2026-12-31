---
name: orchestration
description: 在主会话担任开发总控，按 wayne-mode 拆分任务、分配开发 worktree 和 thread、安排异族模型独立验收并汇总交付。适用于用户要求使用 Orchestration 或让当前会话统筹开发与验收。
---

# Orchestration

把当前会话作为总控。沿用 [wayne-mode](../wayne-mode/SKILL.md) 及其[编排流程](../wayne-mode/playbooks/orchestration.md)，使用现有模型配置和执行权限。

1. 确认用户目标、可观察的验收标准、起始分支和写入范围。按完整用户路径拆分任务，把实现交给负责开发的会话。
2. 从默认分支启动时，总控留在原会话、原分支和原目录。新开开发 thread 时绑定独立的功能分支和 worktree。独立切片并行写入时，各自绑定一对 thread 与 worktree；同一切片续做时复用原有绑定。已有功能 worktree 的复用条件按编排流程核对。
3. 总控依据已有交付证据初审范围与契约，按[编排独立验收](../standard-multi-agent-delivery/SKILL.md#编排独立验收)派发每个切片、返修和集成的验收。总控只调度、初审、安排返修和汇总证据，禁止亲自编写或执行验收用例、复验、跑集成回归或代签。无法派到符合家族要求的验收者时，汇报未验收。
4. 日常改动、返修和验收默认不派发代码审查。正式准备创建 PR 时按 [PR 代码审查](../standard-multi-agent-delivery/SKILL.md#pr-代码审查)集中审查该 PR 完整差异，用户明确要求时才提前审查。已开 PR 的补改依项目规则先复审再推送。提交、推送和创建 PR 均须用户明确授权。
