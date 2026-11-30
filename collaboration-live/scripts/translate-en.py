#!/usr/bin/env python3
"""
translate-en.py — AgentCharter 自动翻译引擎

从中文源（README.md + collaboration/）自动生成英文版（README_EN.md + collaboration_en/）。

用法:
  python scripts/translate-en.py                    # 全量翻译（检测有变更的文件）
  python scripts/translate-en.py --all               # 强制全量翻译所有文件
  python scripts/translate-en.py --check             # 仅检测哪些文件需要翻译（dry-run）
  python scripts/translate-en.py --files README.md collaboration/README.md  # 翻译指定文件

环境变量（用于 CI）:
  LLM_API_KEY      必需 - API 密钥
  LLM_API_BASE     可选 - API 地址，默认 https://api.deepseek.com/v1
  LLM_MODEL        可选 - 模型名，默认 deepseek-chat
  GITHUB_ACTIONS   由 GitHub Actions 自动设置

依赖: 无第三方依赖（标准库 urllib 调用 API）
"""

import hashlib
import json
import os
import sys
import subprocess
from pathlib import Path

# ── 项目根目录 ──────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).resolve().parent
COLLAB_DIR = SCRIPT_DIR.parent                          # collaboration/
PROJECT_ROOT = COLLAB_DIR.parent                        # AgentCharter/

# ── 翻译映射表 ──────────────────────────────────────────────
# 每项: (源文件, 目标文件, 类型)
#   type="translate" → 调用 LLM 翻译内容
#   type="copy"      → 直接复制文件
TRANSLATION_MAP = [
    # 根级 README（中文源 → 英文目标）
    ("README.md",                          "README_EN.md",                        "translate"),

    # collaboration/ 协作文档（中文 → 英文）
    ("collaboration/README.md",             "collaboration_en/README.md",       "translate"),
    ("collaboration/TPM.md",                "collaboration_en/TPM.md",          "translate"),
    ("collaboration/CHARTER.md",            "collaboration_en/CHARTER.md",      "translate"),
    ("collaboration/PROJECT.md",            "collaboration_en/PROJECT.md",      "translate"),
    ("collaboration/REGISTER.md",           "collaboration_en/REGISTER.md",     "translate"),
    ("collaboration/ACTIONS.md",            "collaboration_en/ACTIONS.md",      "translate"),
    ("collaboration/dashboard.md",          "collaboration_en/dashboard.md",    "translate"),
    ("collaboration/review-guide.md",       "collaboration_en/review-guide.md", "translate"),

    # 注: collaboration/scripts/ 下属 copy-dir（脚本三副本字节一致，由回归测试守卫），
    #     其中的 README.md 不再单列 translate 条目——会被 copy-dir 覆盖（死配置）。

    # docs/ 文档目录

    # 模板文件 — 纯代码/模板，直接复制
    ("collaboration/templates/",            "collaboration_en/templates/",      "copy-dir"),

    # scripts/ 目录 — Python 代码，直接复制
    ("collaboration/scripts/",              "collaboration_en/scripts/",        "copy-dir"),
    ("collaboration/scripts/lib/",          "collaboration_en/scripts/lib/",    "copy-dir"),
]

# ── 跳过模式 ────────────────────────────────────────────────
SKIP_PATTERNS = [
    "__pycache__",
    ".pyc",
    ".gitkeep",
]

# ── 系统提示词 ──────────────────────────────────────────────
SYSTEM_PROMPT = """你是一个专业的 Markdown 文档中译英翻译专家。

规则：
1. 将中文 Markdown 内容翻译成地道、专业的英文
2. 保留所有 Markdown 格式（标题、列表、表格、代码块、链接、加粗等）
3. 保留所有代码块内容不变（代码不需要翻译）
4. 保留所有文件路径、URL、命令、文件名不变
5. 保留 emoji 表情符号
6. 表格结构和内容全部翻译（表头、单元格）
7. 代码块中的注释可以翻译，代码本身不翻译
8. 英文版本应使用"you"而不是"one"等正式用法，保持友好专业的语气
9. 不要添加或删除任何实质性内容——只翻译，不改写"""


# ══════════════════════════════════════════════════════════════
#  核心函数
# ══════════════════════════════════════════════════════════════

def get_git_changed_files(target_branch="origin/main"):
    """获取当前分支相比 target_branch 有变更的文件列表。"""
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", target_branch],
            capture_output=True, text=True, cwd=PROJECT_ROOT, timeout=30
        )
        if result.returncode == 0:
            return set(f.strip() for f in result.stdout.splitlines() if f.strip())
    except Exception:
        pass
    return set()


def is_skip_file(path: Path) -> bool:
    """是否应跳过此文件。"""
    for pattern in SKIP_PATTERNS:
        if pattern in path.parts or path.name.endswith(tuple(SKIP_PATTERNS)):
            return True
    return False


def get_file_hash(path: Path) -> str:
    """计算文件 MD5。"""
    if not path.exists():
        return ""
    return hashlib.md5(path.read_bytes()).hexdigest()


# ── 翻译状态记录 ──────────────────────────────────────────────
# 翻译产物与中文源内容必然不同，不能直接比较 src/dst 字节（否则永远误报“需要翻译”）。
# 记录每个源文件「上次成功翻译时」的 MD5，源未变则跳过——省 LLM 调用，也避免 CI churn 提交。
STATE_FILE = PROJECT_ROOT / ".translation-state.json"


def _load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _state_key(src_path: Path) -> str:
    return src_path.relative_to(PROJECT_ROOT).as_posix()


def needs_translation(src_path: Path, dst_path: Path) -> bool:
    """检查源文件是否需要翻译（不存在目标 或 源相对上次翻译已变更）。"""
    if not src_path.exists():
        return False
    if not dst_path.exists():
        return True
    recorded = _load_state().get(_state_key(src_path))
    if recorded is None:
        return True  # 无翻译记录（首次运行或手动翻译过的历史文件）
    return recorded != get_file_hash(src_path)


def call_llm(text: str, system_prompt: str = None) -> str:
    """调用 LLM API 进行翻译。"""
    api_key = os.environ.get("LLM_API_KEY", "")
    api_base = os.environ.get("LLM_API_BASE", "https://api.deepseek.com/v1").rstrip("/")
    model = os.environ.get("LLM_MODEL", "deepseek-chat")

    if not api_key:
        print("⚠️  未设置 LLM_API_KEY 环境变量，使用回退翻译（直译）。", file=sys.stderr)
        return fallback_translate(text)

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": text})

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 16384,
    }

    try:
        import urllib.request
        import ssl
        ctx = ssl.create_default_context()
        req = urllib.request.Request(
            f"{api_base}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )
        with urllib.request.urlopen(req, context=ctx, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"⚠️  LLM API 调用失败: {e}，使用回退翻译。", file=sys.stderr)
        return fallback_translate(text)


def fallback_translate(text: str) -> str:
    """无 API Key 时的回退：标记未翻译。"""
    lines = text.split("\n")
    result = []
    for line in lines:
        stripped = line.strip()
        # 检测是否包含中文（需要翻译）
        if any('\u4e00' <= c <= '\u9fff' for c in stripped):
            result.append(f"> [TODO: translate] {line}")
        else:
            result.append(line)
    return "\n".join(result)


def _record_translation(src_path: Path) -> None:
    """记录源文件翻译完成时的 MD5，供下次增量检测。"""
    state = _load_state()
    state[_state_key(src_path)] = get_file_hash(src_path)
    _save_state(state)


def translate_file(src_path: Path, dst_path: Path) -> bool:
    """翻译单个文件。返回 True 表示成功。"""
    if not src_path.exists():
        print(f"  ⏭️  源文件不存在: {src_path}")
        return False

    src_text = src_path.read_text(encoding="utf-8")

    # 如果源文件没有中文，直接复制
    has_chinese = any('\u4e00' <= c <= '\u9fff' for c in src_text)
    if not has_chinese:
        print(f"  ⏭️  无中文内容，直接复制: {src_path.name}")
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        dst_path.write_text(src_text, encoding="utf-8")
        _record_translation(src_path)
        return True

    print(f"  🔄 翻译中: {src_path.name} → {dst_path.relative_to(PROJECT_ROOT)}")
    translated = call_llm(src_text, SYSTEM_PROMPT)
    # 防呆：API 失败时的回退输出带 [TODO: translate] 标记——不写入，
    # 保留现有英文文件内容，下次运行重试（与 CI「绝不提交破损英文」原则一致）
    if "[TODO: translate]" in translated:
        print(f"  ⛔ 翻译结果含未完成标记，放弃写入: {dst_path.name}", file=sys.stderr)
        return False
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_text(translated, encoding="utf-8")
    _record_translation(src_path)
    return True


def copy_file(src_path: Path, dst_path: Path) -> bool:
    """直接复制文件。"""
    if not src_path.exists():
        return False
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_bytes(src_path.read_bytes())
    return True


def walk_and_process(src_dir: Path, dst_dir: Path, mode: str):
    """递归处理目录。"""
    if not src_dir.exists():
        print(f"  ⏭️  目录不存在: {src_dir}")
        return

    for root, dirs, files in os.walk(str(src_dir)):
        root_path = Path(root)
        # 跳过忽略目录
        dirs[:] = [d for d in dirs if d not in SKIP_PATTERNS]

        for fname in files:
            src_file = root_path / fname
            if is_skip_file(src_file):
                continue
            rel_path = src_file.relative_to(src_dir)
            dst_file = dst_dir / rel_path

            if mode == "copy-dir":
                copy_file(src_file, dst_file)
            elif mode == "translate-dir":
                translate_file(src_file, dst_file)


def build_file_list(all_mode: bool = False, specific_files: list = None) -> list:
    """
    构建需处理的文件列表。
    返回: [(源Path, 目标Path, 类型), ...]
    """
    tasks = []

    for src_rel, dst_rel, mode in TRANSLATION_MAP:
        if mode in ("copy-dir", "translate-dir"):
            src_path = PROJECT_ROOT / src_rel
            dst_path = PROJECT_ROOT / dst_rel
            if specific_files:
                # 只处理匹配的文件
                matched = any(sf.startswith(src_rel.rstrip("/")) for sf in specific_files)
                if not matched:
                    continue
            tasks.append((src_path, dst_path, mode))
        else:
            src_path = PROJECT_ROOT / src_rel
            dst_path = PROJECT_ROOT / dst_rel
            if specific_files and src_rel not in specific_files:
                continue
            tasks.append((src_path, dst_path, mode))

    return tasks


def check_mode():
    """--check: 检测哪些文件需要翻译。"""
    tasks = build_file_list()

    print("🔍 翻译检测报告\n")
    need_update = []

    for src_path, dst_path, mode in tasks:
        if mode in ("copy-dir", "translate-dir"):
            print(f"\n📁 {mode}: {src_path.relative_to(PROJECT_ROOT)}/")
            # 逐文件比较：文件集合必须一致，且 copy-dir 内容必须字节一致（与三副本同步守卫同口径）
            if src_path.exists():
                src_files = set(f.relative_to(src_path) for f in src_path.rglob("*") if f.is_file() and not is_skip_file(f))
                dst_files = set(f.relative_to(dst_path) for f in dst_path.rglob("*") if f.is_file() and not is_skip_file(f)) if dst_path.exists() else set()
                if src_files != dst_files:
                    only_src = sorted(str(f) for f in src_files - dst_files)[:5]
                    only_dst = sorted(str(f) for f in dst_files - src_files)[:5]
                    detail = f"源多: {only_src} " if only_src else ""
                    detail += f"目标多: {only_dst}" if only_dst else ""
                    print(f"   📝 需要同步（源 {len(src_files)} 文件, 目标 {len(dst_files)} 文件）{detail}")
                    need_update.append(src_path)
                elif mode == "copy-dir":
                    drift = [str(f) for f in sorted(src_files)
                             if get_file_hash(src_path / f) != get_file_hash(dst_path / f)]
                    if drift:
                        print(f"   📝 内容漂移（{len(drift)} 文件不一致，前 5: {drift[:5]}）")
                        need_update.append(src_path)
                    else:
                        print(f"   ✅ 已同步（{len(src_files)} 文件）")
                else:
                    print(f"   ✅ 已同步（{len(src_files)} 文件）")
        else:
            status = needs_translation(src_path, dst_path)
            label = "📝 需要翻译" if status else "✅ 已最新"
            print(f"  {label}: {src_path.relative_to(PROJECT_ROOT)}")
            if status:
                need_update.append(src_path)

    print(f"\n{'='*50}")
    if need_update:
        print(f"📝 {len(need_update)} 项需要更新")
    else:
        print("✅ 全部已最新")
    return 0  # check 模式始终返回 0（只是报告）


def run(all_mode=False, specific_files=None, check_only=False):
    """主执行函数。"""
    if check_only:
        return check_mode()

    print("=" * 60)
    print("  AgentCharter 自动翻译引擎")
    print("  源: README.md + collaboration/  (中文)")
    print("  目标: README_EN.md + collaboration_en/ (英文)")
    print("=" * 60)

    tasks = build_file_list(all_mode, specific_files)
    translated_count = 0
    copied_count = 0
    skipped_count = 0

    for src_path, dst_path, mode in tasks:
        if mode == "copy-dir":
            print(f"\n📁 复制目录: {src_path.relative_to(PROJECT_ROOT)}/")
            walk_and_process(src_path, dst_path, mode)
            copied_count += 1
        elif mode == "translate-dir":
            print(f"\n📁 翻译目录: {src_path.relative_to(PROJECT_ROOT)}/")
            walk_and_process(src_path, dst_path, mode)
            translated_count += 1
        elif mode == "translate":
            if all_mode or needs_translation(src_path, dst_path):
                if translate_file(src_path, dst_path):
                    translated_count += 1
                else:
                    skipped_count += 1
            else:
                print(f"  ✅ 已最新: {src_path.relative_to(PROJECT_ROOT)}")
                skipped_count += 1
        else:  # copy
            copy_file(src_path, dst_path)
            copied_count += 1

    print(f"\n{'='*60}")
    print(f"  完成: {translated_count} 翻译 | {copied_count} 复制 | {skipped_count} 跳过")
    if not os.environ.get("LLM_API_KEY"):
        print("  ⚠️  未设置 LLM_API_KEY — 未翻译内容已标记 [TODO: translate]")
    print(f"{'='*60}")

    return 0


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="AgentCharter 中译英自动翻译引擎")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true", help="强制全量翻译所有文件")
    group.add_argument("--check", action="store_true", help="仅检测，不翻译")
    group.add_argument("--files", nargs="+", help="翻译指定文件（相对路径）")

    args = parser.parse_args()

    sys.exit(run(
        all_mode=args.all or os.environ.get("TRANSLATE_ALL") == "1",
        specific_files=args.files,
        check_only=args.check,
    ))
