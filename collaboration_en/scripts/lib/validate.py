"""
File content validation and cross-reference checking for AgentCharter collaboration files.

Validates:
- Required header fields exist within the first 40 lines of each .md file.
- Cross-references to TASK_NNN / REPORT_NNN / REVISION_NNN files are
  resolvable in the inbox or archive directories.
- Filename naming conventions (via the ``naming`` module).

Path resolution
---------------
``scripts/lib/validate.py`` → ``../../../collaboration/``

Pure Python stdlib, zero external dependencies.
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Allow running as ``python lib/validate.py ...`` from the ``scripts/`` dir.
_THIS_DIR = Path(__file__).resolve().parent  # scripts/lib
_SCRIPTS_DIR = _THIS_DIR.parent  # scripts
_PROJECT_ROOT = _SCRIPTS_DIR.parent  # AgentCharter root

# Import sibling module ``naming`` — flat import, consistent with other lib modules
sys.path.insert(0, str(_THIS_DIR))
from naming import classify, validate_name, guess_type  # noqa: E402

# ---------------------------------------------------------------------------
# Expected header fields
# ---------------------------------------------------------------------------

EXPECTED_HEADERS: Dict[str, List[str]] = {
    "TASK": ["分派人", "执行人", "优先级"],
    "REPORT": ["提交人", "日期", "状态", "对应"],
    "REVIEW_REPORT": ["审查人", "日期", "对应"],
    "DECISION": ["结对", "时间"],
    "PROACTIVE_REPORT": ["提交人", "日期"],
    "BLOCKING": ["提交人", "日期", "优先级"],
    "BLOCKING_REPLY": ["回复人", "日期"],
    "NOTICE": ["发布人", "日期", "目标受众", "优先级"],
    "REPLY": ["来源报告", "处理日期", "提交人"],
    "REVISION": ["分派人", "执行人", "日期", "优先级", "对应"],
    "REVIEW_TASK": ["审查人", "被审查人", "优先级"],
    "TASK_TEST": ["分派人", "测试员", "日期", "优先级", "关联"],
    "TEST_REPORT": ["测试员", "日期", "对应", "测试类型", "总体结论"],
    "TODO": [],
    "LOG_ENTRY": [],
}

EXPECTED_HEADERS_EN: Dict[str, List[str]] = {
    "TASK": ["Dispatcher", "Executor", "Priority"],
    "REPORT": ["Author", "Date", "Status", "Task"],
    "REVIEW_REPORT": ["Reviewer", "Date", "Corresponding"],
    "DECISION": ["Pair", "Time"],
    "PROACTIVE_REPORT": ["Author", "Date"],
    "BLOCKING": ["Blocker", "Date", "Priority"],
    "BLOCKING_REPLY": ["Resolver", "Date"],
    "NOTICE": ["Publisher", "Date", "Target", "Priority"],
    "REPLY": ["Source Report", "Processing Date", "Submitter"],
    "REVISION": ["Dispatcher", "Executor", "Date", "Priority", "Corresponding"],
    "REVIEW_TASK": ["Dispatcher", "Reviewer", "Priority"],
    "TASK_TEST": ["Dispatcher", "Tester", "Date", "Priority", "Related"],
    "TEST_REPORT": ["Tester", "Date", "Related", "Test Round", "Overall"],
    "TODO": [],
    "LOG_ENTRY": [],
}

# ---------------------------------------------------------------------------
# Cross-reference patterns
# ---------------------------------------------------------------------------

# Regex: matches TASK_NNN, REPORT_NNN, REVISION_NNN in the content
_XREF_PATTERNS: Dict[str, str] = {
    "TASK": r"TASK_\d{3}",
    "REPORT": r"REPORT_\d{3}",
    "REVISION": r"REVISION_\d{3}",
}

# Directories to search, relative to project root
_XREF_DIRS: Dict[str, List[str]] = {
    "TASK": [
        "inbox",
        "archive/inbox",
    ],
    "REPORT": [
        "outbox",
        "archive/outbox",
    ],
    "REVISION": [
        "inbox",
        "archive/inbox",
    ],
}


# ---------------------------------------------------------------------------
# validate_content
# ---------------------------------------------------------------------------

def validate_content(filepath: Path, file_type: str) -> List[str]:
    """Check that all required header fields appear in the first 40 lines.

    Bilingual-tolerant: each required field is matched against its Chinese AND
    English synonym (index-aligned in ``EXPECTED_HEADERS`` / ``EXPECTED_HEADERS_EN``).
    Either language satisfying the field counts as present — templates are
    copied untranslated, so an English-path instance still produces
    Chinese-header files.

    Args:
        filepath: Path to the .md file.
        file_type: One of the ``EXPECTED_HEADERS`` keys.

    Returns:
        A list of missing field names (empty when all are present).
    """
    required_cn = EXPECTED_HEADERS.get(file_type, [])
    required_en = EXPECTED_HEADERS_EN.get(file_type, [])
    if not required_cn:
        return []

    try:
        text = filepath.read_text(encoding="utf-8")
    except Exception:
        return ["<cannot read file>"]

    head = "\n".join(text.splitlines()[:40])
    missing = []
    for i, cn_field in enumerate(required_cn):
        en_field = required_en[i] if i < len(required_en) else cn_field
        if cn_field not in head and en_field not in head:
            missing.append(cn_field)
    return missing


# ---------------------------------------------------------------------------
# validate_cross_ref
# ---------------------------------------------------------------------------

def validate_cross_ref(filepath: Path, file_type: str) -> List[str]:
    """Verify that cross-referenced files exist on disk.

    Scans the file content for references like ``TASK_042``, ``REPORT_013``,
    or ``REVISION_005``, then checks whether a file with that exact prefix
    exists in any of the configured inbox / archive directories.

    Args:
        filepath: Path to the .md file.
        file_type: Ignored (all cross-ref types are always checked).

    Returns:
        A list of missing reference descriptions (e.g. ``TASK_042``).
    """
    try:
        text = filepath.read_text(encoding="utf-8")
    except Exception:
        return [f"<cannot read {filepath.name}>"]

    missing: List[str] = []
    seen: set = set()

    for ref_type, pattern in _XREF_PATTERNS.items():
        for match in re.finditer(pattern, text):
            ref_name = match.group()
            # Build candidate filenames: TASK_042.md, TASK_042_*.md, etc.
            candidates = _candidate_filenames(ref_name)
            if not _any_exists(candidates, _XREF_DIRS[ref_type]):
                if ref_name not in seen:
                    seen.add(ref_name)
                    missing.append(ref_name)

    return missing


def _candidate_filenames(ref_name: str) -> List[str]:
    """Return possible filenames for a cross-reference."""
    # e.g. TASK_042 → TASK_042.md, TASK_042_*.md  (but we check prefix)
    return [ref_name]


def _any_exists(ref_names: List[str], search_dirs: List[str]) -> bool:
    """Return True if *any* filename matching a ref prefix exists in *search_dirs*."""
    for rel_dir in search_dirs:
        search_path = _PROJECT_ROOT / rel_dir
        if not search_path.is_dir():
            continue
        for fpath in search_path.iterdir():
            if not fpath.is_file():
                continue
            name = fpath.stem  # filename without .md
            # Check if the reference (e.g. TASK_042) is a prefix of the filename
            for ref in ref_names:
                if name.startswith(ref):
                    return True
    return False


# ---------------------------------------------------------------------------
# validate_all / validate_file
# ---------------------------------------------------------------------------

ValidationResult = Dict[str, object]


def validate_all(directory: Path) -> Dict[str, object]:
    """Scan all ``.md`` files in *directory* and validate each one.

    For every file:
    1. Validate the filename via ``naming.validate_name``.
    2. If the type is recognised (or guessed from its prefix), run
       ``validate_content`` and ``validate_cross_ref``.

    Args:
        directory: A pathlib.Path pointing to a directory of .md files.

    Returns:
        ``{"summary": {"total", "passed", "failed"}, "files": [per-file dicts]}``
    """
    if not isinstance(directory, Path):
        directory = Path(directory)

    if not directory.is_dir():
        return {
            "summary": {"total": 1, "passed": 0, "failed": 1},
            "files": [{"filepath": str(directory), "error": "Directory not found"}],
        }

    md_files = sorted(directory.glob("*.md"))
    if not md_files:
        return {
            "summary": {"total": 0, "passed": 0, "failed": 0},
            "files": [{"filepath": str(directory), "warning": "No .md files found"}],
        }

    results: List[ValidationResult] = [validate_file(fp) for fp in md_files]
    passed = sum(
        1
        for r in results
        if r["name_valid"] and not r["missing_headers"] and not r["missing_refs"]
    )
    return {
        "summary": {
            "total": len(results),
            "passed": passed,
            "failed": len(results) - passed,
        },
        "files": results,
    }


def validate_file(filepath: Path) -> ValidationResult:
    """Validate a single file: name, content headers, and cross-references.

    Args:
        filepath: Path to the .md file.

    Returns:
        A dict with keys: ``filepath``, ``file_type``, ``name_valid``,
        ``name_error``, ``missing_headers``, ``missing_refs``.
    """
    result: ValidationResult = {
        "filepath": str(filepath),
        "file_type": "UNKNOWN",
        "name_valid": False,
        "name_error": "",
        "missing_headers": [],
        "missing_refs": [],
    }

    name = filepath.name
    is_template = "templates" in str(filepath).lower()

    name_valid, detected, name_err = validate_name(name, is_template=is_template)
    result["file_type"] = detected
    result["name_valid"] = name_valid
    result["name_error"] = name_err

    if detected == "UNKNOWN":
        # 命名不合规 ≠ 内容免检：按前缀猜型后仍做内容与交叉引用校验
        guessed = guess_type(name)
        if guessed:
            result["guessed_type"] = guessed
            result["missing_headers"] = validate_content(filepath, guessed)
            # DECISION 是叙事文档，正文含大量格式示例（REPORT_042 等），
            # 交叉引用校验会产生假阳性 — 仅做内容头校验
            if guessed != "DECISION":
                result["missing_refs"] = validate_cross_ref(filepath, guessed)
    else:
        result["missing_headers"] = validate_content(filepath, detected)
        # DECISION 跳过交叉引用校验（同上：示例文本误报）
        if detected != "DECISION":
            result["missing_refs"] = validate_cross_ref(filepath, detected)

    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    """Entry point for ``python lib/validate.py PATH``.

    - If *PATH* is a single file, validate it and print JSON.
    - If *PATH* is a directory, validate all ``.md`` files inside and print JSON.
    """
    if len(sys.argv) < 2:
        print("Usage: python lib/validate.py <file.md | directory>", file=sys.stderr)
        return 1

    target = Path(sys.argv[1])

    if target.is_file():
        r = validate_file(target)
        output = {
            "summary": {
                "total": 1,
                "passed": 1 if (r["name_valid"] and not r["missing_headers"] and not r["missing_refs"]) else 0,
                "failed": 0 if (r["name_valid"] and not r["missing_headers"] and not r["missing_refs"]) else 1,
            },
            "files": [r],
        }
    elif target.is_dir():
        output = validate_all(target)
    else:
        print(f"Error: {target} is neither a file nor a directory", file=sys.stderr)
        return 1

    json.dump(output, sys.stdout, ensure_ascii=False, indent=2)
    print()

    return 0 if output["summary"]["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
