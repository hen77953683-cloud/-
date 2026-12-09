#!/usr/bin/env python3
"""
用途：在 Pull Request 中自动检查 AI 是否遵守 AGENTS.md 的协作规则。
输入：环境变量 HEAD_REF（PR 分支名）、BASE_SHA、HEAD_SHA；在仓库根目录运行。
输出：违规时打印原因并以退出码 1 结束；通过时退出码 0。
依赖：Python 3.8+、git。

检查项：
  1. 分支名必须是 ai/<agent>/<项目名>-<简称>（非 ai/ 开头的分支视为 human，跳过检查）
  2. AI 分支不得修改受保护文件
  3. AI 分支修改的每个项目目录，都必须有该 AI 持有且未过期的锁
  4. 提交信息必须是 "[<agent>] <项目名>: <说明>"
"""
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

AGENTS = {"codex", "grok", "minimax", "claude", "gemini"}
PROTECTED_FILES = {"AGENTS.md", "CLAUDE.md", "GEMINI.md", "GROK.md", "MINIMAX.md"}
PROTECTED_DIRS = (".github/", ".gemini/", ".claude/", ".ai/scripts/")
PROJECT_ROOTS = ("项目/", "开发工具/")


def git(*args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=off", *args],
                          check=True, capture_output=True, text=True).stdout


def project_of(path: str):
    if path.startswith("项目/"):
        parts = path.split("/")
        return parts[1] if len(parts) > 2 else None
    if path.startswith("开发工具/"):
        return "开发工具"
    return None


def read_lock(name: str):
    path = os.path.join(".ai", "locks", f"{name}.lock")
    if not os.path.exists(path):
        return None
    data = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if ":" in line:
                k, v = line.split(":", 1)
                data[k.strip()] = v.strip()
    return data


def main() -> int:
    branch = os.environ.get("HEAD_REF", "")
    base, head = os.environ["BASE_SHA"], os.environ["HEAD_SHA"]

    m = re.match(r"^ai/([a-z0-9]+)/(.+)$", branch)
    if not branch.startswith("ai/"):
        print(f"分支 {branch} 不是 AI 分支，按 human 处理，跳过检查。")
        return 0
    errors = []
    if not m or m.group(1) not in AGENTS:
        print(f"❌ 分支名 {branch} 不符合 ai/<agent>/<项目名>-<简称>，agent 必须是 {sorted(AGENTS)}")
        return 1
    agent = m.group(1)

    changed = [p for p in git("diff", "--name-only", f"{base}...{head}").splitlines() if p]

    # 2. 受保护文件
    for p in changed:
        if p in PROTECTED_FILES or p.startswith(PROTECTED_DIRS):
            errors.append(f"受保护文件不允许 AI 修改：{p}")

    # 3. 锁
    now = datetime.now(timezone.utc)
    for proj in sorted({project_of(p) for p in changed} - {None}):
        lock = read_lock(proj)
        if not lock:
            errors.append(f"修改了 {proj}，但没有 .ai/locks/{proj}.lock")
            continue
        if lock.get("agent") != agent:
            errors.append(f"{proj} 的锁属于 {lock.get('agent')}，不是 {agent}")
        try:
            exp = datetime.fromisoformat(lock.get("expires", "").replace("Z", "+00:00"))
            if exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            if exp < now:
                errors.append(f"{proj} 的锁已过期（{lock.get('expires')}），请续期")
        except ValueError:
            errors.append(f"{proj} 的锁 expires 格式错误：{lock.get('expires')}")

    # 4. 提交信息
    pattern = re.compile(rf"^\[{agent}\] [^:：]+[:：] .+")
    for line in git("log", "--format=%h %s", f"{base}..{head}").splitlines():
        sha, _, subject = line.partition(" ")
        if subject.startswith("Merge "):
            continue
        if not pattern.match(subject):
            errors.append(f"提交 {sha} 信息不符合 '[{agent}] <项目名>: <说明>'：{subject}")

    if errors:
        print("❌ AI 协作规则检查未通过（详见 AGENTS.md）：")
        for e in errors:
            print("  -", e)
        return 1
    print(f"✅ {agent} 的 PR 符合协作规则。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
