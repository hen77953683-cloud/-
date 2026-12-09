# 工作仓库（多 AI 协作）

本仓库集中管理各业务项目，并支持 **Codex、Grok（GrokBot）、MiniMax、Claude、Gemini** 多个 AI 直接读写协作。
所有 AI 的协作规则统一写在 [`AGENTS.md`](./AGENTS.md)，通过「项目归属 + 锁文件 + 独立分支 + PR 自动检查」保证互不冲突。

## 项目目录

| 项目 | 说明 | 主负责 AI |
|---|---|---|
| [拼多多](./项目/拼多多/) | 店铺运营、活动、订单售后 | codex |
| [乐致工作台](./项目/乐致工作台/) | 内部工作台 | claude |
| [Blender自动建模](./项目/Blender自动建模/) | Blender Python 自动建模 | codex |
| [淘宝](./项目/淘宝/) | 店铺运营、详情页、推广 | claude |
| [阿里](./项目/阿里/) | 1688 / 阿里系业务 | gemini |
| [线下管理](./项目/线下管理/) | 门店、仓库、人员 | minimax |
| [日常操作](./项目/日常操作/) | 日常 SOP 与脚本 | grok |
| [财务](./项目/财务/) | 账单、对账、报表模板 | claude |
| [开发工具](./开发工具/) | 工具收录知识库 | gemini |

## 各 AI 如何读取规则

| AI | 自动读取的文件 |
|---|---|
| Codex | `AGENTS.md` |
| Claude Code | `CLAUDE.md`（通过 `@AGENTS.md` 导入）+ `.claude/settings.json`（禁止改规则文件、禁止 force push） |
| Gemini CLI | `.gemini/settings.json` 配置同时加载 `AGENTS.md` 和 `GEMINI.md` |
| Grok / GrokBot | `GROK.md` → `AGENTS.md` |
| MiniMax | `MINIMAX.md` → `AGENTS.md` |

> 如果某个 AI 工具不会自动读取文件，在对话开头告诉它：「先阅读仓库根目录的 AGENTS.md 并严格遵守，你的 agent id 是 xxx」。
>
> 📋 每个项目可直接复制的开头提示词：[`.ai/开头提示词.md`](./.ai/开头提示词.md)

## 协作流程

```mermaid
flowchart LR
    A[git pull main] --> B{项目锁空闲?}
    B -- 否 --> X[停止并报告用户]
    B -- 是 --> C[认领: TASKS.md + 锁文件 推送到 main]
    C --> D[在 ai/agent/项目-任务 分支工作]
    D --> E[开 PR]
    E --> F{AI 协作规则检查}
    F -- 不通过 --> D
    F -- 通过 --> G[人类审核合并]
    G --> H[删除锁 / 任务标记已完成]
```

## 目录结构

```
├── AGENTS.md            # 唯一权威规则
├── CLAUDE.md / GEMINI.md / GROK.md / MINIMAX.md   # 各 AI 入口
├── .ai/
│   ├── TASKS.md         # 共享任务表
│   ├── locks/           # 项目锁
│   └── scripts/         # 检查脚本
├── .github/workflows/   # PR 自动检查
├── 项目/<项目名>/{文档,脚本,数据}/
└── 开发工具/            # 工具收录
```
