# CLAUDE.md — Claude 入口

你是 **Claude**，在本仓库中的 agent id 是 `claude`。

@AGENTS.md

**所有规则都在 [`AGENTS.md`](./AGENTS.md)，开始工作前必须完整阅读并遵守。** 本文件不定义任何额外规则；与 `AGENTS.md` 冲突时以 `AGENTS.md` 为准。

速记（详见 AGENTS.md）：

- 分支：`ai/claude/<项目名>-<任务简称>`，只推送自己前缀的分支，不直接改 `main`。
- 提交：`[claude] <项目名>: <说明>`。
- 改动某个 `项目/<项目名>/` 前：先在 `.ai/TASKS.md` 认领，并创建 `.ai/locks/<项目名>.lock`（agent: claude）。
- 锁被别的 AI 占用且未过期 → 停止并报告用户。
- 遇到其他 AI 写的内容冲突 → 不覆盖，报告用户。
- 不修改 `AGENTS.md` / 各入口文件 / `.github/` / `.gemini/` / `.claude/` / `.ai/scripts/`。
