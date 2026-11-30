"""
Filename generation and naming validation for AgentCharter collaboration files.

Handles the ``_author@recipient`` naming convention for all defined file types.
Pure Python stdlib only — zero external dependencies.
"""

import re
from datetime import date as _date
from datetime import datetime as _datetime
from typing import Optional, Tuple

# ---------------------------------------------------------------------------
# Segment building blocks
# ---------------------------------------------------------------------------
# 标识段（author/recipient）：大写字母/数字，段内可用连字符（如 TPM-PAIR、TRI-PAIR）
_IDENT = r"[A-Z0-9]+(?:-[A-Z0-9]+)*"
# 描述段（DESC）：同标识段规则
_DESC = _IDENT

# ---------------------------------------------------------------------------
# Regex patterns — actual files (real numbers, dates, uppercase identifiers)
# ---------------------------------------------------------------------------
NAME_PATTERNS: dict[str, str] = {
    "TASK": rf"^TASK_\d{{3}}_{_DESC}_{_IDENT}@{_IDENT}\.md$",
    "REPORT": rf"^REPORT_\d{{3}}(?:_R\d+)?_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "REVIEW_REPORT": rf"^REVIEW_REPORT_\d{{3}}(?:_R\d+)?_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "DECISION": rf"^DECISION_\d{{3}}_\d{{8}}_{_IDENT}\.md$",
    "PROACTIVE_REPORT": rf"^PROACTIVE_REPORT_\d{{3}}_{_DESC}_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "BLOCKING": rf"^BLOCKING_\d{{3}}_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "BLOCKING_REPLY": rf"^BLOCKING_REPLY_\d{{3}}_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "NOTICE": rf"^NOTICE_\d{{3}}_{_DESC}_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "REPLY": rf"^REPLY_\d{{3}}_{_DESC}_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "REVISION": rf"^REVISION_\d{{3}}[A-Z]?(?:_R\d+)?_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "REVIEW_TASK": rf"^REVIEW_TASK_\d{{3}}(?:_{_DESC})?_{_IDENT}@{_IDENT}\.md$",
    "TASK_TEST": rf"^TASK_TEST_\d{{3}}_{_DESC}_{_IDENT}@{_IDENT}\.md$",
    "TEST_REPORT": rf"^TEST_REPORT_\d{{3}}_\d{{8}}_{_IDENT}@{_IDENT}\.md$",
    "TODO": rf"^TODO_\d{{3}}_{_DESC}_{_DESC}\.md$",
    "LOG_ENTRY": r"^LOG_ENTRY\.md$",
}

# ---------------------------------------------------------------------------
# Template base patterns — use placeholders NNN, DATE, lower-case identifiers
# ---------------------------------------------------------------------------
TEMPLATE_BASE_PATTERNS: dict[str, str] = {
    "TASK": rf"^TASK_NNN_{_DESC}_[a-z]+@[a-z]+\.md$",
    "REPORT": rf"^REPORT_NNN(?:_R[0-9]+)?_DATE_[a-z]+@[a-z]+\.md$",
    "REVIEW_REPORT": rf"^REVIEW_REPORT_NNN(?:_R[0-9]+)?_DATE_[a-z]+@[a-z]+\.md$",
    "DECISION": rf"^DECISION_NNN_DATE_{_IDENT}\.md$",
    "PROACTIVE_REPORT": rf"^PROACTIVE_REPORT_NNN_{_DESC}_DATE_[a-z]+@[a-z]+\.md$",
    "BLOCKING": rf"^BLOCKING_NNN_DATE_[a-z]+@[a-z]+\.md$",
    "BLOCKING_REPLY": rf"^BLOCKING_REPLY_NNN_DATE_[a-z]+@[a-z]+\.md$",
    "NOTICE": rf"^NOTICE_NNN_{_DESC}_DATE_[a-z]+@[a-z]+\.md$",
    "REPLY": rf"^REPLY_NNN_{_DESC}_DATE_[a-z]+@[a-z]+\.md$",
    "REVISION": rf"^REVISION_NNN[A-Z]?(?:_R[0-9]+)?_DATE_[a-z]+@[a-z]+\.md$",
    "REVIEW_TASK": rf"^REVIEW_TASK_NNN(?:_{_DESC})?_[a-z]+@[a-z]+\.md$",
    "TASK_TEST": rf"^TASK_TEST_NNN_{_DESC}_[a-z]+@[a-z]+\.md$",
    "TEST_REPORT": rf"^TEST_REPORT_NNN_DATE_[a-z]+@[a-z]+\.md$",
    "TODO": rf"^TODO_NNN_{_DESC}_{_DESC}\.md$",
    "LOG_ENTRY": r"^LOG_ENTRY\.md$",
}

# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

ALL_TYPES: tuple[str, ...] = tuple(NAME_PATTERNS.keys())

# Types whose filename includes a free-text description segment
_TYPES_WITH_DESC = frozenset({"TASK", "PROACTIVE_REPORT", "NOTICE", "REPLY", "TODO"})

# 前缀猜型用：长类型优先（避免 REVIEW_REPORT 被 REVIEW_ 或 REVIEW_TASK 抢匹配）
_PREFIX_ORDER: tuple[str, ...] = tuple(sorted(ALL_TYPES, key=len, reverse=True))


def guess_type(filename: str) -> Optional[str]:
    """Best-effort type guess by longest TYPE_ prefix match.

    Used by the validator so that a file whose name fails the exact pattern
    still receives content checks (UNKNOWN 必免检 — 不再成立).
    """
    upper = filename.upper()
    for t in _PREFIX_ORDER:
        if upper.startswith(t + "_") or upper == t + ".MD":
            return t
    return None


def get_type_pattern(file_type: str, is_template: bool = False) -> Optional[str]:
    """Return the regex pattern string for *file_type*.

    When *is_template* is ``True`` the template-base pattern is returned;
    otherwise the real-filename pattern is returned.  Returns ``None`` when
    *file_type* is unknown.
    """
    if is_template:
        return TEMPLATE_BASE_PATTERNS.get(file_type)
    return NAME_PATTERNS.get(file_type)


def generate_filename(
    file_type: str,
    author: str,
    recipient: str,
    nnn: Optional[str] = None,
    date: Optional[str] = None,
    desc: Optional[str] = None,
    round: Optional[int] = None,
    source: Optional[str] = None,
) -> str:
    """Auto-generate a compliant filename for the given *file_type*.

    Parameters
    ----------
    file_type:
        One of the ``ALL_TYPES`` constants (e.g. ``"REPORT"``).
    author:
        Author identifier (uppercase, e.g. ``"KIMI"``).
    recipient:
        Recipient identifier (uppercase, e.g. ``"TPM"``).  Ignored for types
        that do not carry a ``@recipient`` suffix.
    nnn:
        Three-digit numeric sequence (or ``"NNN"`` placeholder).  When
        *None* it defaults to ``"NNN"``.
    date:
        Date in ``YYYYMMDD`` format.  When *None* today's date is used.
    desc:
        Description / short-name segment.  Only required (and used) for
        types that embed a free-text description: ``TASK``,
        ``PROACTIVE_REPORT``, ``NOTICE``, ``REPLY``, ``TODO``.

    round:
        Round number for multi-round review (e.g. ``1`` → ``_R1``).
        Only applicable to ``REPORT``, ``REVIEW_REPORT``, ``REVISION``.

    Returns
    -------
    str
        A fully-formed filename such as ``REPORT_042_20260610_KIMI@TPM.md``
        or ``REPORT_042_R1_20260610_KIMI@TPM.md``.
    """
    if file_type not in NAME_PATTERNS:
        raise ValueError(f"Unknown file type: {file_type!r}")

    nnn = nnn if nnn is not None else "NNN"
    date = date if date is not None else _date.today().strftime("%Y%m%d")

    # Normalise identifiers: uppercase, strip whitespace
    author = author.strip().upper()
    recipient = recipient.strip().upper()

    # Dispatch per type  —  each branch mirrors the corresponding regex.
    if file_type == "TASK":
        # TASK_NNN_DESC_AUTHOR@RECIPIENT.md
        _require_desc(desc, file_type)
        return f"TASK_{nnn}_{desc}_{author}@{recipient}.md"

    round_suffix = f"_R{round}" if round else ""

    if file_type == "REPORT":
        return f"REPORT_{nnn}{round_suffix}_{date}_{author}@{recipient}.md"

    if file_type == "REVIEW_REPORT":
        return f"REVIEW_REPORT_{nnn}{round_suffix}_{date}_{author}@{recipient}.md"

    if file_type == "DECISION":
        # No @recipient
        return f"DECISION_{nnn}_{date}_{author}.md"

    if file_type == "PROACTIVE_REPORT":
        _require_desc(desc, file_type)
        return f"PROACTIVE_REPORT_{nnn}_{desc}_{date}_{author}@{recipient}.md"

    if file_type == "BLOCKING":
        return f"BLOCKING_{nnn}_{date}_{author}@{recipient}.md"

    if file_type == "BLOCKING_REPLY":
        return f"BLOCKING_REPLY_{nnn}_{date}_{author}@{recipient}.md"

    if file_type == "NOTICE":
        _require_desc(desc, file_type)
        return f"NOTICE_{nnn}_{desc}_{date}_{author}@{recipient}.md"

    if file_type == "REPLY":
        _require_desc(desc, file_type)
        return f"REPLY_{nnn}_{desc}_{date}_{author}@{recipient}.md"

    if file_type == "REVISION":
        return f"REVISION_{nnn}{round_suffix}_{date}_{author}@{recipient}.md"

    if file_type == "REVIEW_TASK":
        # DESC 段可选（历史实例 REVIEW_TASK_036_SCRIPTS-REVIEW_TPM@KIMI.md 带描述）
        d = f"_{desc}" if desc else ""
        return f"REVIEW_TASK_{nnn}{d}_{author}@{recipient}.md"

    if file_type == "TASK_TEST":
        _require_desc(desc, file_type)
        return f"TASK_TEST_{nnn}_{desc}_{author}@{recipient}.md"

    if file_type == "TEST_REPORT":
        return f"TEST_REPORT_{nnn}_{date}_{author}@{recipient}.md"

    if file_type == "TODO":
        _require_desc(desc, file_type)
        # TODO has no @recipient; segments are DESC + SOURCE（来源，缺省用 author）
        src = (source or author or "TPM").strip().upper() or "TPM"
        return f"TODO_{nnn}_{desc}_{src}.md"

    if file_type == "LOG_ENTRY":
        return "LOG_ENTRY.md"

    # Should never reach here because of the early check above.
    raise ValueError(f"Unknown file type: {file_type!r}")


def _require_desc(desc: Optional[str], file_type: str) -> None:
    if not desc:
        raise ValueError(
            f"A description segment is required for file type {file_type!r}"
        )


# ---------------------------------------------------------------------------
# Classification & validation
# ---------------------------------------------------------------------------

def classify(filename: str, is_template: bool = False) -> str:
    """Detect the file type from *filename*.

    Tries the real-filename patterns first; when *is_template* is ``True``
    and no real pattern matched, the template-placeholder patterns are
    attempted.  Returns the type string (e.g. ``"REPORT"``) or
    ``"UNKNOWN"``.
    """
    # Real filenames first
    for ttype, pattern in NAME_PATTERNS.items():
        if re.match(pattern, filename, re.IGNORECASE):
            return ttype
    # Template names (placeholders)
    if is_template:
        for ttype, pattern in TEMPLATE_BASE_PATTERNS.items():
            if re.match(pattern, filename, re.IGNORECASE):
                return ttype
    return "UNKNOWN"


def validate_name(
    filename: str, is_template: bool = False
) -> Tuple[bool, str, str]:
    """Validate a filename against the naming conventions.

    Returns
    -------
    (is_valid, detected_type, error_message)
        *is_valid* is ``True`` when the name matched any recognised pattern.
        *detected_type* is the matched type or ``"UNKNOWN"``.
        *error_message* is empty when valid, otherwise a human-readable
        description of why the name was rejected.
    """
    detected = classify(filename, is_template=is_template)

    if detected == "UNKNOWN":
        return False, "UNKNOWN", f"Filename does not match any known pattern: {filename!r}"

    # Verify it matches the appropriate pattern(s) for that type
    patterns_to_check = [NAME_PATTERNS.get(detected)]
    if is_template:
        patterns_to_check.append(TEMPLATE_BASE_PATTERNS.get(detected))

    matched = False
    for pat in patterns_to_check:
        if pat and re.match(pat, filename, re.IGNORECASE):
            matched = True
            break
    if not matched:
        return False, detected, f"Filename {filename!r} partially matches type {detected!r} but fails the exact pattern"

    # 额外规范校验（仅真实文件；模板含小写占位符不适用）
    if not is_template:
        stem = filename[:-3] if filename.lower().endswith(".md") else filename
        if stem != stem.upper():
            return False, detected, "标识必须大写：文件名中不得出现小写字母"
        for seg in re.findall(r"\d{8}", filename):
            try:
                _datetime.strptime(seg, "%Y%m%d")
            except ValueError:
                return False, detected, f"非法日期段（不是有效日历日期）: {seg}"

    return True, detected, ""

    return False, detected, f"Filename {filename!r} partially matches type {detected!r} but fails the exact pattern"


# ---------------------------------------------------------------------------
# Convenience: compiled lookup (optional pre-compilation for repeated use)
# ---------------------------------------------------------------------------
_COMPILED_NAME: dict[str, re.Pattern] = {}
_COMPILED_TEMPLATE: dict[str, re.Pattern] = {}


def _get_compiled(file_type: str, is_template: bool = False) -> Optional[re.Pattern]:
    """Return a cached compiled regex for *file_type*."""
    cache = _COMPILED_TEMPLATE if is_template else _COMPILED_NAME
    if file_type not in cache:
        raw = get_type_pattern(file_type, is_template=is_template)
        if raw is None:
            return None
        cache[file_type] = re.compile(raw)
    return cache[file_type]
