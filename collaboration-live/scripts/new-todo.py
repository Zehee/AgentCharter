#!/usr/bin/env python3
"""new-todo.py — 创建 TODO（body 模式，TPM 专属）

用法:
    python new-todo.py NAME < body.md
    python new-todo.py NAME --body body.md

TODO 自增编号；SOURCE 段从 body 的「来源/Source」元信息提取，缺省用作者名。
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import run_body_and_exit, get_redlines_string
import json

if __name__ == "__main__":
    args = sys.argv[1:]
    agent = args[0].upper() if args else None
    ref = None
    body_file = None
    i = 1
    while i < len(args):
        if args[i].startswith("{"):
            print(json.dumps({
                "error": "JSON 传入方案已废除。",
                "hint": f"请使用 body 模式：cat body.md | python new-todo.py NAME，或调用 charterTool('NAME', 'TODO', body='...')",
                "redlines": get_redlines_string(),
            }, ensure_ascii=False, indent=2))
            sys.exit(1)
        if args[i] == "--ref" and i + 1 < len(args):
            ref = args[i + 1]
            i += 2
        elif args[i] == "--body" and i + 1 < len(args):
            body_file = args[i + 1]
            i += 2
        else:
            i += 1
    run_body_and_exit("TODO", agent, ref=ref, body_file=body_file)
