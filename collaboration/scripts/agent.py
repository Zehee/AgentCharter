#!/usr/bin/env python3
"""agent.py — 外部 Agent 入口。巡检只扫 @自己，可用命令为子集。

用法:
    python agent.py               → 框架信息
    python agent.py NAME          → 身份 + 巡检（@NAME 过滤）
    python agent.py NAME command  → 执行命令
"""

import json
import subprocess
import sys
from pathlib import Path

# Fix Windows GBK encoding issue
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR / "lib"))

from actions import validate_agent, get_role
from patrol import patrol
from redlines import get_redlines_string

# 外部 Agent 可用命令（TPM 独占的 new-task/new-revision/new-review-task/new-notice/new-reply 不在此列）
COMMANDS = [
    "new-report.py",
    "new-review-report.py",
    "new-proactive-report.py",
    "new-decision.py",
    "new-blocking.py",
    "new-blocking-reply.py",
    "validate-file.py",
]


def show_framework_info():
    redlines = get_redlines_string()
    print(json.dumps({
        "framework": "AgentCharter",
        "entry": "agent.py — 外部 Agent 入口",
        "available_commands": COMMANDS,
        "usage": "python agent.py <你的名字>",
        "example": "python agent.py KIMI",
        "note": "协议层是基石，脚本层是增强。没有 Python？协议层本身运转完好。",
        "tpm_entry": "TPM 请使用 python tpm.py",
        "redlines": redlines,
    }, ensure_ascii=False, indent=2))


def show_agent_info(agent_name: str):
    agent = validate_agent(agent_name)
    if not agent:
        print(json.dumps({"error": f"无效的 Agent 名称: {agent_name}"}, ensure_ascii=False))
        sys.exit(1)

    role_info = get_role(agent_name)
    patrol_result = patrol(agent_name)  # 只扫 @agent_name
    redlines = get_redlines_string()

    pending = patrol_result.get("total_pending", 0)
    suggested = f"你有 {pending} 个待办任务。" if pending > 0 else "当前无待办任务。"

    print(json.dumps({
        "agent": agent_name,
        "role": role_info.get("role", "?"),
        "available_commands": COMMANDS,
        "patrol": patrol_result,
        "suggested": suggested,
        "redlines": redlines,
    }, ensure_ascii=False, indent=2))


def forward_command(agent_name: str, cmd: str, extra_args: list[str] = None):
    cmd_path = SCRIPT_DIR / cmd
    if not cmd_path.exists():
        print(json.dumps({"error": f"命令不存在: {cmd}"}, ensure_ascii=False))
        sys.exit(1)

    cmd_args = [sys.executable, str(cmd_path), agent_name] + (extra_args or [])

    # 子进程强制 UTF-8 输出，父进程必须按 UTF-8 解码（Windows 默认 GBK 会失败）
    result = subprocess.run(
        cmd_args, capture_output=True, text=True, timeout=30,
        encoding="utf-8", errors="replace",
    )
    print(result.stdout)
    if result.stderr:
        print(result.stderr, file=sys.stderr)

    sys.exit(result.returncode)


def main():
    args = sys.argv[1:]

    if not args:
        show_framework_info()
        return

    agent_name = args[0].upper()

    if len(args) == 1:
        show_agent_info(agent_name)
        return

    cmd = args[1]
    extra_args = args[2:]

    # JSON 传入方案已废除：如果 old-style JSON 被传入，直接提示使用 body 模式
    if extra_args and extra_args[0].startswith("{"):
        print(json.dumps({
            "error": "JSON 传入方案已废除。",
            "hint": f"请使用 body 模式：python {cmd} {agent_name} --ref NNN --body body.md，或调用 charterTool('{agent_name}', '{cmd.replace('new-', '').replace('.py', '').upper()}', body='...', ref='...')",
            "redlines": get_redlines_string(),
        }, ensure_ascii=False, indent=2))
        sys.exit(1)

    # 命令白名单：只允许执行 COMMANDS 中注册的脚本，拒绝任意路径
    cmd_map = {name.replace(".py", ""): name for name in COMMANDS}
    script = cmd_map.get(cmd)
    if script is None:
        print(json.dumps({
            "error": f"未知命令: {cmd}",
            "available_commands": sorted(cmd_map),
            "redlines": get_redlines_string(),
        }, ensure_ascii=False, indent=2))
        sys.exit(1)
    forward_command(agent_name, script, extra_args)


if __name__ == "__main__":
    main()
