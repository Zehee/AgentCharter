"""AgentCharter 脚本层回归测试（零第三方依赖，python -m unittest discover -s tests）

覆盖：
- naming: 命名生成/校验往返、连字符标识、轮次段、大写与日期强校验、前缀猜型
- validate: validate_all 返回 dict 契约（防「恒假通过」回归）、UNKNOWN 免检修复
- actions: ACTIONS.md 中英双语表头解析
- charterTool: 沙箱内创建态全链路（TASK/REPORT/REVIEW_REPORT 范式目录）
"""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "collaboration" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "lib"))

import naming  # noqa: E402
import validate as validate_mod  # noqa: E402
import actions as actions_mod  # noqa: E402


class TestNaming(unittest.TestCase):
    """命名生成与校验（R2 修复点）"""

    def test_roundtrip_all_types(self):
        cases = [
            ("TASK", dict(nnn="042", desc="ADD-LOGIN", author="KIMI", recipient="TPM"),
             "TASK_042_ADD-LOGIN_KIMI@TPM.md"),
            ("REPORT", dict(nnn="042", date="20261120", author="KIMI", recipient="TPM"),
             "REPORT_042_20261120_KIMI@TPM.md"),
            ("REPORT", dict(nnn="042", round=1, date="20261120", author="KIMI", recipient="TPM"),
             "REPORT_042_R1_20261120_KIMI@TPM.md"),
            ("DECISION", dict(nnn="018", date="20260609", author="TPM-PAIR", recipient=""),
             "DECISION_018_20260609_TPM-PAIR.md"),
            ("REVIEW_TASK", dict(nnn="036", desc="SCRIPTS-REVIEW", author="TPM", recipient="KIMI"),
             "REVIEW_TASK_036_SCRIPTS-REVIEW_TPM@KIMI.md"),
            ("REVIEW_TASK", dict(nnn="036", author="TPM", recipient="KIMI"),
             "REVIEW_TASK_036_TPM@KIMI.md"),
            ("TODO", dict(nnn="001", desc="PAIR-SESSION", source="DECISION-001", author="TPM", recipient=""),
             "TODO_001_PAIR-SESSION_DECISION-001.md"),
        ]
        for ftype, kwargs, expected in cases:
            got = naming.generate_filename(ftype, **kwargs)
            self.assertEqual(got, expected, ftype)
            ok, detected, err = naming.validate_name(got)
            self.assertTrue(ok, f"{got}: {err}")
            self.assertEqual(detected, ftype)

    def test_hyphenated_identities_accepted(self):
        # R2 修复：连字符标识（live 实例 25 份 DECISION 曾全部 UNKNOWN）
        for name in (
            "DECISION_018_20260609_TPM-PAIR.md",
            "DECISION_021_20260610_TRI-PAIR.md",
            "REPORT_042_20261120_KIMI-PAIR@TPM.md",
        ):
            ok, _, err = naming.validate_name(name)
            self.assertTrue(ok, f"{name}: {err}")

    def test_lowercase_rejected(self):
        ok, _, err = naming.validate_name("task_042_add-login_KIMI@TPM.md")
        self.assertFalse(ok)
        self.assertIn("大写", err)

    def test_invalid_calendar_date_rejected(self):
        ok, _, err = naming.validate_name("REPORT_042_20261345_KIMI@TPM.md")
        self.assertFalse(ok)
        self.assertIn("日期", err)

    def test_guess_type_prefix_priority(self):
        # 长类型优先，避免 REVIEW_REPORT 被 REVIEW_TASK 截胡
        self.assertEqual(naming.guess_type("REVIEW_REPORT_042_X.md"), "REVIEW_REPORT")
        self.assertEqual(naming.guess_type("REVIEW_TASK_036_X.md"), "REVIEW_TASK")
        self.assertEqual(naming.guess_type("REPLY_003_X.md"), "REPLY")
        self.assertIsNone(naming.guess_type("random_file.md"))


class TestValidateContract(unittest.TestCase):
    """validate_all 契约（R2 修复点：原返回 list 导致调用方恒假通过）"""

    def test_validate_all_returns_summary_dict(self):
        result = validate_mod.validate_all(SCRIPTS.parent / "templates")
        self.assertIsInstance(result, dict)
        self.assertIn("summary", result)
        for key in ("total", "passed", "failed"):
            self.assertIn(key, result["summary"])
        self.assertIn("files", result)

    def test_validate_all_accepts_str_path(self):
        # 原 P0：传 str 崩溃 AttributeError
        result = validate_mod.validate_all(str(SCRIPTS.parent / "templates"))
        self.assertIsInstance(result, dict)

    def test_bilingual_headers_both_accepted(self):
        # 双语表头兼容：中文模板 copy 到英文路径实例后，中文表头不再被英文表头集误报
        with tempfile.TemporaryDirectory() as tmp:
            cn = Path(tmp) / "collaboration_en" / "outbox"
            cn.mkdir(parents=True)
            p = cn / "REPORT_001_20261120_KIMI@TPM.md"
            p.write_text(
                "# REPORT_001\n\n**提交人**: KIMI\n**日期**: 2026-11-20\n**状态**: 已完成\n**对应**: TASK_001\n",
                encoding="utf-8",
            )
            r = validate_mod.validate_file(p)
            self.assertEqual(r["missing_headers"], [], r["missing_headers"])
        # UNKNOWN 免检修复：命名不合规的 REPLY 也应做内容校验（guessed_type）
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "REPLY_003_20260610_TPM@KIMI-PAIR.md"  # 缺 DESC 段 → 命名不合规
            p.write_text("body", encoding="utf-8")
            r = validate_mod.validate_file(p)
            self.assertFalse(r["name_valid"])
            self.assertEqual(r.get("guessed_type"), "REPLY")
            self.assertTrue(r["missing_headers"])  # 内容头校验已执行


class TestActionsBilingual(unittest.TestCase):
    """ACTIONS.md 中英双语表头解析（R2 修复点）"""

    def _parse(self, text):
        lines = text.splitlines()
        return actions_mod._parse_channel_types(lines), actions_mod._parse_collaboration_links(lines)

    def test_chinese_headers(self):
        channels, links = self._parse(
            "| 通道 | 用途 | 方向 |\n|---|---|---|\n| `inbox/TASK` | 任务分派 | TPM → 执行者 |\n"
            "## 协作链路\n| 动作 | 发起方 → 接收方 | 通道 |\n|---|---|---|\n| 分配任务 | TPM → KIMI | inbox/TASK |\n"
        )
        self.assertEqual(len(channels), 1)
        self.assertEqual(len(links), 1)
        self.assertEqual(channels[0]["通道"], "inbox/TASK")

    def test_english_headers(self):
        channels, links = self._parse(
            "| Channel | Purpose | Direction |\n|---|---|---|\n| `inbox/TASK` | Dispatch | TPM → Executor |\n"
            "## Collaboration Links\n| Action | From → To | Channel |\n|---|---|---|\n| Assign | TPM → KIMI | inbox/TASK |\n"
        )
        self.assertEqual(len(channels), 1)
        self.assertEqual(len(links), 1)
        self.assertEqual(channels[0]["通道"], "inbox/TASK")  # 键名已归一为中文
        self.assertEqual(links[0]["发起方 → 接收方"], "TPM → KIMI")


class TestCharterToolSandbox(unittest.TestCase):
    """创建态全链路（隔离沙箱，不污染真实 collaboration/）"""

    def setUp(self):
        import _common
        import registry
        import template as template_mod

        self._saved = {m: (m.COLLAB_DIR if hasattr(m, "COLLAB_DIR") else None) for m in ()}
        self._mods = [_common, registry, template_mod]
        self._old = {id(m): getattr(m, "COLLAB_DIR", None) for m in self._mods}

        self.sandbox = Path(tempfile.mkdtemp(prefix="acharter-test-"))
        for d in ("inbox", "outbox", "decisions", "todos"):
            (self.sandbox / d).mkdir()
        shutil.copytree(SCRIPTS.parent / "templates", self.sandbox / "templates")
        (self.sandbox / "ACTIONS.md").write_text(
            "# 链路\n\n## 通道类型\n\n| 通道 | 用途 | 方向 |\n|---|---|---|\n"
            "| `inbox/TASK` | 任务分派 | TPM → 执行者 |\n| `outbox/REPORT` | 报告 | 执行者 → TPM |\n"
            "| `inbox/REVIEW_REPORT` | 审查（自循环） | Reviewer → 执行者 |\n\n"
            "## 协作链路\n\n| 动作 | 发起方 → 接收方 | 通道 |\n|---|---|---|\n"
            "| 分配任务 | TPM → KIMI | inbox/TASK |\n| 提交报告 | KIMI → TPM | outbox/REPORT |\n",
            encoding="utf-8",
        )
        # 模块级常量指向沙箱
        for m in self._mods:
            if hasattr(m, "COLLAB_DIR"):
                m.COLLAB_DIR = self.sandbox
        actions_mod._ACTIONS_PATH = self.sandbox / "ACTIONS.md"
        self._common = _common

    def tearDown(self):
        for m, old in zip(self._mods, self._old.values()):
            if old is not None:
                m.COLLAB_DIR = old
        actions_mod._ACTIONS_PATH = ROOT / "collaboration" / "ACTIONS.md"
        shutil.rmtree(self.sandbox, ignore_errors=True)

    def test_create_task_and_report(self):
        r1 = self._common.charterTool("TPM", "TASK",
                                      body="# TASK: x\n\n- **分派人**: TPM\n- **执行人**: KIMI\n- **优先级**: P1\n")
        self.assertNotIn("error", r1, r1.get("error"))
        self.assertTrue((self.sandbox / "inbox" / r1["filename"]).exists())

        nnn = r1["filename"].split("_")[1]
        r2 = self._common.charterTool("KIMI", "REPORT",
                                      body="# REPORT\n\n- **提交人**: KIMI\n- **日期**: 2026-11-20\n"
                                           "- **状态**: 已完成\n- **对应**: %s\n" % nnn,
                                      ref=nnn)
        self.assertNotIn("error", r2, r2.get("error"))
        self.assertTrue((self.sandbox / "outbox" / r2["filename"]).exists())

    def test_review_report_self_loop_dir(self):
        # 先建被审查的 TASK_001，REVIEW_REPORT 的 ref 关联校验才能通过
        seed = self._common.charterTool("TPM", "TASK",
                                        body="# TASK: x\n\n- **分派人**: TPM\n- **执行人**: KIMI\n- **优先级**: P1\n")
        self.assertNotIn("error", seed, seed.get("error"))
        r = self._common.charterTool("TPM", "REVIEW_REPORT",
                                     body="# REVIEW_REPORT\n\n- **审查人**: TPM\n- **日期**: 2026-11-20\n- **对应**: 001\n",
                                     ref="001", target_dir="inbox")
        self.assertNotIn("error", r, r.get("error"))
        self.assertTrue((self.sandbox / "inbox" / r["filename"]).exists())

    def test_tpm_only_type_enforced(self):
        r = self._common.charterTool("KIMI", "TASK", body="# x\n")
        self.assertIn("error", r)

    def test_all_creatable_types_matrix(self):
        """全类型创建矩阵 — 每个 CREATABLE_TYPES 成员至少被真实创建一次。"""
        import _common

        def make(ftype, name, body, ref=None, **kw):
            r = self._common.charterTool(name, ftype, body=body, ref=ref, **kw)
            self.assertNotIn("error", r, f"{ftype}: {r.get('error')}")
            return r

        # 前置文件（自增类型）
        task = make("TASK", "TPM",
                    "# TASK: base\n\n- **分派人**: TPM\n- **执行人**: KIMI\n- **优先级**: P1\n")
        task_nnn = task["filename"].split("_")[1]
        make("TASK_TEST", "TPM",
             "# TASK_TEST\n\n- **分派人**: TPM\n- **测试员**: KIMI\n- **优先级**: P1\n- **关联**: TASK_%s\n" % task_nnn)
        make("DECISION", "KIMI", "# DECISION: choose A over B\n")
        make("TODO", "TPM", "# TODO: later\n\n- **来源**: DECISION-001\n")

        # ref 关联类型（前置对象齐全）
        make("REPORT", "KIMI",
             "# REPORT\n\n- **提交人**: KIMI\n- **日期**: 2026-11-20\n- **状态**: 已完成\n- **对应**: %s\n" % task_nnn,
             ref=task_nnn)
        make("REVIEW_REPORT", "TPM",
             "# REVIEW_REPORT\n\n- **审查人**: TPM\n- **日期**: 2026-11-20\n- **对应**: %s\n" % task_nnn,
             ref=task_nnn, target_dir="inbox")
        make("REVIEW_TASK", "TPM",
             "# REVIEW_TASK\n\n- **审查人**: KIMI\n- **被审查人**: KIMI\n- **优先级**: P1\n",
             ref=task_nnn)
        make("REVISION", "TPM",
             "# REVISION\n\n- **分派人**: TPM\n- **执行人**: KIMI\n- **日期**: 2026-11-20\n- **优先级**: P1\n- **对应**: %s\n" % task_nnn,
             ref=task_nnn)
        make("PROACTIVE_REPORT", "KIMI",
             "# PROACTIVE_REPORT: idea\n\n**提交人**: KIMI\n**日期**: 2026-11-20\n\n建议增加导出\n")
        make("NOTICE", "TPM",
             "# NOTICE\n\n- **发布人**: TPM\n- **日期**: 2026-11-20\n- **目标受众**: ALL\n- **优先级**: P2\n内容\n")
        make("REPLY", "TPM",
             "# REPLY\n\n- **来源报告**: PROACTIVE_REPORT_001\n- **处理日期**: 2026-11-20\n- **提交人**: TPM\n已处理\n")
        blocking = make("BLOCKING", "KIMI",
                        "# BLOCKING\n\n- **提交人**: KIMI\n- **日期**: 2026-11-20\n- **优先级**: P1\n等待输入\n")
        blocking_nnn = blocking["filename"].split("_")[1]
        make("BLOCKING_REPLY", "TPM",
             "# BLOCKING_REPLY\n\n- **回复人**: TPM\n- **日期**: 2026-11-20\n已解除\n",
             ref=blocking_nnn)
        make("TEST_REPORT", "KIMI",
             "# TEST_REPORT\n\n- **测试员**: KIMI\n- **日期**: 2026-11-20\n- **对应**: 001\n- **测试类型**: 手动\n- **总体结论**: 通过\n",
             ref="001")

        # 范式一（TPM 直接审查）：REVISION 引 REPORT 而非 REVIEW_REPORT —— review-guide.md 范式一路径
        for p in (self.sandbox / "inbox").glob("REVIEW_REPORT_*.md"):
            p.unlink()
        make("REVISION", "TPM",
             "# REVISION\n\n- **分派人**: TPM\n- **执行人**: KIMI\n- **日期**: 2026-11-20\n- **优先级**: P1\n- **对应**: %s\n" % task_nnn,
             ref=task_nnn)

        # 覆盖断言：14 种可创建类型全部落盘
        expected = _common.CREATABLE_TYPES
        made = {p.name.split("_")[0] if not p.name.startswith(("REVIEW_REPORT", "BLOCKING_REPLY", "TASK_TEST", "TEST_REPORT", "PROACTIVE_REPORT"))
                else p.name.split("_")[0] + ("_" + p.name.split("_")[1] if p.name.startswith(("REVIEW_REPORT", "BLOCKING_REPLY", "TASK_TEST", "TEST_REPORT", "PROACTIVE_REPORT")) else "")
                for p in self.sandbox.rglob("*.md")}
        for ftype in expected:
            base = ftype if ftype not in ("REVIEW_REPORT", "BLOCKING_REPLY", "TASK_TEST", "TEST_REPORT", "PROACTIVE_REPORT") else ftype
            self.assertTrue(any(p.name.startswith(ftype + "_") for p in self.sandbox.rglob("*.md")),
                            f"{ftype} 未被创建")


class TestScriptCopiesSync(unittest.TestCase):
    """三副本 scripts 同步纪律（collaboration / collaboration_en / collaboration-live）

    脚本层修复必须先落规范副本再同步到另外两个副本 — 本测试防止「修一处漏两处」。
    """

    def test_py_files_identical_across_copies(self):
        canonical = ROOT / "collaboration" / "scripts"
        copies = [ROOT / "collaboration_en" / "scripts", ROOT / "collaboration-live" / "scripts"]
        rel_files = sorted(p.relative_to(canonical) for p in canonical.rglob("*.py")
                           if "__pycache__" not in p.parts)
        self.assertGreater(len(rel_files), 10, "规范副本应有足量脚本")
        for copy in copies:
            # 多余文件检测（曾出现 scripts/scripts/ 嵌套残留）
            extra = [p.relative_to(copy) for p in copy.rglob("*.py")
                     if "__pycache__" not in p.parts and p.relative_to(copy) not in rel_files]
            self.assertEqual(extra, [], f"{copy} 有规范副本之外的多余脚本: {extra}")
            for rel in rel_files:
                a = (canonical / rel).read_text(encoding="utf-8")
                b = (copy / rel).read_text(encoding="utf-8")
                self.assertEqual(a, b, f"脚本副本不同步: {copy / rel}")

    def test_templates_identical_across_copies(self):
        canonical = ROOT / "collaboration" / "templates"
        copies = [ROOT / "collaboration_en" / "templates", ROOT / "collaboration-live" / "templates"]
        rel_files = sorted(p.relative_to(canonical) for p in canonical.rglob("*.md"))
        self.assertGreaterEqual(len(rel_files), 16, "15 模板 + 索引")
        for copy in copies:
            for rel in rel_files:
                a = (canonical / rel).read_text(encoding="utf-8")
                b = (copy / rel).read_text(encoding="utf-8")
                self.assertEqual(a, b, f"模板副本不同步: {copy / rel}")

    def test_live_readme_tracks_framework(self):
        """live README 是框架 README 的同步副本，唯一允许差异是 👑 签名行（R59/R72 曾反复滞后）。"""
        import difflib
        framework = (ROOT / "collaboration" / "README.md").read_text(encoding="utf-8").splitlines()
        live = (ROOT / "collaboration-live" / "README.md").read_text(encoding="utf-8").splitlines()
        diffs = [
            line for line in difflib.unified_diff(framework, live, lineterm="", n=0)
            if line.startswith(("+", "-")) and not line.startswith(("+++", "---"))
        ]
        allowed = [d for d in diffs if "TPM-PAIR" in d or "替换为你的名字" in d]
        self.assertEqual(diffs, allowed, f"live README 与框架出现签名行以外的差异: {diffs}")

    def test_live_tpm_identical_to_framework(self):
        a = (ROOT / "collaboration" / "TPM.md").read_text(encoding="utf-8")
        b = (ROOT / "collaboration-live" / "TPM.md").read_text(encoding="utf-8")
        self.assertEqual(a, b, "live TPM.md 应与框架逐字一致（框架规范文件）")


class TestCLIWhitelists(unittest.TestCase):
    """CLI 命令白名单完整性（R23 回归：new-todo.py 曾被白名单遗漏）

    断言对存储约定（是否带 .py 后缀）不敏感——白名单条目与断言值统一去后缀比较。
    """

    @staticmethod
    def _normalized(commands):
        return [c.replace(".py", "") for c in commands]

    def test_tpm_commands_cover_tpm_only_types(self):
        import tpm as tpm_mod
        import _common

        tpm_cmds = self._normalized(tpm_mod.COMMANDS)
        # 每个 TPM 独占创建类型都必须有专属 CLI 入口
        cli_by_type = {
            "TASK": "new-task",
            "TASK_TEST": "new-task-test",
            "REVISION": "new-revision",
            "NOTICE": "new-notice",
            "REVIEW_TASK": "new-review-task",
            "REPLY": "new-reply",
            "TODO": "new-todo",
        }
        for ftype, cli in cli_by_type.items():
            self.assertIn(cli, tpm_cmds, f"{ftype} 的 {cli} 不在 tpm.py 白名单")
        for ftype in _common.TPM_ONLY_TYPES:
            expected = "new-" + ftype.lower().replace("_", "-")
            self.assertIn(expected, tpm_cmds, f"{ftype}: {expected} 缺失")

    def test_agent_commands_exclude_tpm_only(self):
        import agent as agent_mod
        import _common

        agent_cmds = self._normalized(agent_mod.COMMANDS)
        for ftype in _common.TPM_ONLY_TYPES:
            cli = "new-" + ftype.lower().replace("_", "-")
            self.assertNotIn(cli, agent_cmds, f"TPM 专属 {cli} 不应出现在 agent.py 白名单")


class TestRedlines(unittest.TestCase):
    """红线读取与双语解析（红线随每次脚本调用自动输出）"""

    def _read(self, charter_text, tmp):
        import redlines
        p = Path(tmp) / "CHARTER.md"
        p.write_text(charter_text, encoding="utf-8")
        old = redlines.COLLAB_DIR
        redlines.COLLAB_DIR = Path(tmp)
        try:
            return redlines.read_redlines()
        finally:
            redlines.COLLAB_DIR = old

    def test_chinese_redlines(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            rules = self._read(
                "## 七、红线\n\n```\n没有文件 = 没有发生 — 规则一 ！\nGit 禁令 — 规则二 ！\n```\n",
                tmp,
            )
        self.assertEqual(rules, ["规则一", "规则二"])

    def test_english_redlines(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            rules = self._read(
                "## 7. Redlines\n\n```\nNo file = it didn't happen — rule one ！\nGit ban — rule two ！\n```\n",
                tmp,
            )
        self.assertEqual(rules, ["rule one", "rule two"])

    def test_missing_charter(self):
        import tempfile
        import redlines
        with tempfile.TemporaryDirectory() as tmp:
            old = redlines.COLLAB_DIR
            redlines.COLLAB_DIR = Path(tmp)
            try:
                rules = redlines.read_redlines()
            finally:
                redlines.COLLAB_DIR = old
        self.assertEqual(rules, ["未找到 CHARTER.md"])


class TestReadMarker(unittest.TestCase):
    """已读标记双语判定（R16 修复点）"""

    def test_both_languages(self):
        from _common import _has_read_marker
        self.assertTrue(_has_read_marker("> ✅ 已读 BY TPM @ 2026-11-20"))
        self.assertTrue(_has_read_marker("> ✅ READ BY KIMI @ 2026-11-20"))
        self.assertFalse(_has_read_marker("> 无标记"))


class TestReadmeSnapshot(unittest.TestCase):
    """README 实例规模快照数字与 live 实测一致性守卫。

    live 实例演进后 README 的硬编码数字会漂移——本测试失败即提醒更新
    README（中英）与 dashboard 的快照数字。
    """

    def test_readme_counts_match_live(self):
        live = ROOT / "collaboration-live"
        n_tasks = len({f.name.split("_")[1] for f in (live / "archive" / "inbox").glob("TASK_*.md")}
                      | {f.name.split("_")[1] for f in (live / "inbox").glob("TASK_*.md")})
        n_decisions = len({f.name.split("_")[1] for f in (live / "decisions").glob("DECISION_*.md")}
                          | {f.name.split("_")[1] for f in (live / "archive" / "decisions").glob("DECISION_*.md")})
        n_todos = len(list((live / "todos").glob("TODO_*.md")))

        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"{n_decisions} 份 DECISION", readme, f"README DECISION 数字漂移（实测 {n_decisions}）")
        self.assertIn(f"{n_tasks} 份 TASK", readme, f"README TASK 数字漂移（实测 {n_tasks}）")
        self.assertIn(f"{n_todos} 份 TODO", readme, f"README TODO 数字漂移（实测 {n_todos}）")

        readme_en = (ROOT / "README_EN.md").read_text(encoding="utf-8")
        self.assertIn(f"{n_decisions} DECISIONs", readme_en)
        self.assertIn(f"{n_tasks} TASKs", readme_en)
        self.assertIn(f"{n_todos} TODOs", readme_en)


class TestParserRobustness(unittest.TestCase):
    """R53 教训回归：HTML 注释里的示例表格曾被表格解析器误读（3 假身份进 agents 集）"""

    def test_html_comment_examples_do_not_pollute_parsing(self):
        import tempfile
        import actions as actions_mod
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ACTIONS.md"
            p.write_text(
                "# 链路\n\n<!-- 填表示例：\n| 动作 | 发起方 → 接收方 | 通道 |\n"
                "| 分配任务 | TPM → KIMI | inbox/TASK |\n-->\n\n"
                "## 协作链路\n\n| 动作 | 发起方 → 接收方 | 通道 |\n|---|---|---|\n| | | |\n",
                encoding="utf-8",
            )
            rows = actions_mod._parse_collaboration_links(p.read_text(encoding="utf-8").splitlines())
            self.assertEqual(rows, [], "注释中的示例表格不应被解析为真链路")

    def test_prose_guidance_does_not_pollute_parsing(self):
        import tempfile
        import actions as actions_mod
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ACTIONS.md"
            p.write_text(
                "# 链路\n\n<!-- TPM 填表。行格式：分配任务 | TPM → KIMI | inbox/TASK -->\n\n"
                "## 协作链路\n\n| 动作 | 发起方 → 接收方 | 通道 |\n|---|---|---|\n| | | |\n",
                encoding="utf-8",
            )
            rows = actions_mod._parse_collaboration_links(p.read_text(encoding="utf-8").splitlines())
            self.assertEqual(rows, [], "引导文字不应被解析为真链路")


class TestArchive(unittest.TestCase):
    """归档逻辑守卫（archive.py 移动文件 + 追加标记，高风险操作）"""

    def test_dir_map_covers_all_flow_dirs(self):
        # daily-check 的流向表与 archive 的 DIR_MAP 应同源（subprocess 隔离，避免 sys.path 冲突）
        import json
        import subprocess
        code = "\n".join([
            "import json, importlib.util as iu",
            "def load(name, filename):",
            "    spec = iu.spec_from_file_location(name, filename)",
            "    m = iu.module_from_spec(spec)",
            "    spec.loader.exec_module(m)",
            "    return m",
            "dc = load('daily_check', 'daily-check.py')",
            "ar = load('archive', 'archive.py')",
            "missing = [f for f, d in dc.FALLBACK_FLOWS.items() if d not in ar.DIR_MAP]",
            "print(json.dumps(missing))",
        ])
        r = subprocess.run([sys.executable, "-c", code], capture_output=True,
                           text=True, encoding="utf-8", errors="replace",
                           cwd=str(ROOT / "collaboration" / "scripts"))
        missing = json.loads(r.stdout)
        # LOG_ENTRY 例外：README §1.4「日志只追加」——logs/ 永不归档，无 DIR_MAP 映射是设计语义
        self.assertEqual([m for m in missing if m != "LOG_ENTRY"], [],
                         f"FALLBACK_FLOWS 中无 DIR_MAP 归档映射的目录: {missing}")

    def test_archive_single_moves_and_marks(self):
        import tempfile
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "archive_test", ROOT / "collaboration" / "scripts" / "archive.py")
        archive = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(archive)
        with tempfile.TemporaryDirectory() as tmp:
            old = archive.COLLAB_DIR
            archive.COLLAB_DIR = Path(tmp)
            try:
                inbox = Path(tmp) / "inbox"
                inbox.mkdir()
                f = inbox / "TASK_099_TEST_TPM@KIMI.md"
                f.write_text("# TASK_099\n", encoding="utf-8")
                r = archive.archive_single(f)
                self.assertNotIn("error", r, r.get("error"))
                self.assertFalse(f.exists(), "原文件应被移动")
                target = Path(tmp) / "archive" / "inbox" / f.name
                self.assertTrue(target.exists())
                text = target.read_text(encoding="utf-8")
                self.assertIn("已归档", text, "应追加归档标记")
            finally:
                archive.COLLAB_DIR = old


class TestReadmeParity(unittest.TestCase):
    """R81/R87 教训回归：外层 README_EN 与 README 的章节结构必须对齐（EN 曾缺失整节）"""

    def test_section_count_parity(self):
        import re
        cn = re.findall(r"^## ", (ROOT / "README.md").read_text(encoding="utf-8"), re.M)
        en = re.findall(r"^## ", (ROOT / "README_EN.md").read_text(encoding="utf-8"), re.M)
        self.assertEqual(len(cn), len(en), f"README 章节数不一致：CN {len(cn)} vs EN {len(en)}")

    def test_no_missing_multilingual_section(self):
        en = (ROOT / "README_EN.md").read_text(encoding="utf-8")
        self.assertIn("Multilingual Maintenance", en, "EN 缺多语言维护节（R87 曾缺失整节）")


def _load_hyphen_module(path: Path, name: str):
    """加载带连字符文件名的脚本模块（daily-check.py / translate-en.py）。"""
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


daily_check = _load_hyphen_module(SCRIPTS / "daily-check.py", "daily_check")
translate_en = _load_hyphen_module(SCRIPTS / "translate-en.py", "translate_en")


class TestCheckContentProse(unittest.TestCase):
    """R101 回归：行内代码中的 {{var}} 是占位符引用，不是未填充字段（DECISION_023/024 误报）"""

    def _check(self, text: str) -> dict:
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "DECISION_999_20260101_TEST.md"
            f.write_text(text, encoding="utf-8")
            return daily_check.check_content(f)

    def test_inline_code_placeholder_not_flagged(self):
        result = self._check("统一占位符为 `{{变量名}}`；`generate_filename` 增加 `{{round}}` 参数")
        self.assertEqual(result["unfilled_fields"], [])

    def test_bare_placeholder_flagged(self):
        result = self._check("TITLE: {{TITLE}}\nOWNER: {{OWNER}}\n")
        self.assertEqual(len(result["unfilled_fields"]), 2)

    def test_named_exclusions_still_excluded(self):
        result = self._check("{{NNN}} {{DATE}} {{author}} {{recipient}}")
        self.assertEqual(result["unfilled_fields"], [])


class TestTranslationState(unittest.TestCase):
    """R101 回归：翻译增量检测必须基于「上次翻译时的源哈希」状态记录（src/dst 字节永不相等 → 恒误报）"""

    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.tmp = Path(self.td.name)
        self.old_root = translate_en.PROJECT_ROOT
        self.old_state = translate_en.STATE_FILE
        translate_en.PROJECT_ROOT = self.tmp
        translate_en.STATE_FILE = self.tmp / ".translation-state.json"

    def tearDown(self):
        translate_en.PROJECT_ROOT = self.old_root
        translate_en.STATE_FILE = self.old_state
        self.td.cleanup()

    def _mk(self, name: str, text: str) -> Path:
        f = self.tmp / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        return f

    def test_dst_missing_needs_translation(self):
        src = self._mk("README.md", "# 中文源")
        self.assertTrue(translate_en.needs_translation(src, self.tmp / "README_EN.md"))

    def test_no_record_needs_translation(self):
        src = self._mk("README.md", "# 中文源")
        dst = self._mk("README_EN.md", "# Source")
        self.assertTrue(translate_en.needs_translation(src, dst))

    def test_recorded_unchanged_skips(self):
        src = self._mk("README.md", "# 中文源")
        dst = self._mk("README_EN.md", "# Source")
        translate_en._record_translation(src)
        self.assertFalse(translate_en.needs_translation(src, dst))

    def test_source_changed_retranslates(self):
        src = self._mk("README.md", "# 中文源")
        dst = self._mk("README_EN.md", "# Source")
        translate_en._record_translation(src)
        src.write_text("# 中文源 v2", encoding="utf-8")
        self.assertTrue(translate_en.needs_translation(src, dst))

    def test_state_persists_as_json(self):
        src = self._mk("collaboration/README.md", "# 规则")
        translate_en._record_translation(src)
        import json
        data = json.loads(translate_en.STATE_FILE.read_text(encoding="utf-8"))
        self.assertEqual(data, {"collaboration/README.md": translate_en.get_file_hash(src)})

    def test_translate_file_refuses_todo_markers(self):
        src = self._mk("README.md", "# 中文源")
        dst = self.tmp / "README_EN.md"
        old_llm = translate_en.call_llm
        translate_en.call_llm = lambda text, system_prompt=None: "> [TODO: translate] # 中文源"
        try:
            ok = translate_en.translate_file(src, dst)
        finally:
            translate_en.call_llm = old_llm
        self.assertFalse(ok, "TODO 标记输出必须拒绝写入")
        self.assertFalse(dst.exists(), "不得覆盖现有英文文件")
        self.assertFalse(translate_en.STATE_FILE.exists(), "失败不得记录状态")

    def test_translate_file_success_records_state(self):
        src = self._mk("README.md", "# 中文源")
        dst = self.tmp / "README_EN.md"
        old_llm = translate_en.call_llm
        translate_en.call_llm = lambda text, system_prompt=None: "# Source (translated)"
        try:
            ok = translate_en.translate_file(src, dst)
        finally:
            translate_en.call_llm = old_llm
        self.assertTrue(ok)
        self.assertEqual(dst.read_text(encoding="utf-8"), "# Source (translated)")
        self.assertFalse(translate_en.needs_translation(src, dst))


class TestCLIRoutingMatrix(unittest.TestCase):
    """R107 回归：CLI 白名单运行时路由——静态清单测试（TestCLIWhitelists）之外，
    用子进程实测 agent.py / tpm.py 的转发拒绝/接受行为（白名单漏洞 = 旗舰通道不可达）。"""

    @classmethod
    def setUpClass(cls):
        import subprocess
        cls.subprocess = subprocess
        cls.sandbox = Path(tempfile.mkdtemp(prefix="acharter-cli-"))
        shutil.copytree(SCRIPTS, cls.sandbox / "scripts",
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SCRIPTS.parent / "templates", cls.sandbox / "templates")
        for d in ("inbox", "outbox", "decisions", "todos", "archive"):
            (cls.sandbox / d).mkdir()
        (cls.sandbox / "ACTIONS.md").write_text(
            "# 链路\n\n## 通道类型\n\n| 通道 | 用途 | 方向 |\n|---|---|---|\n"
            "| `inbox/TASK` | 任务分派 | TPM → 执行者 |\n| `outbox/REPORT` | 报告 | 执行者 → TPM |\n"
            "| `outbox/PROACTIVE_REPORT` | 主动报告 | 执行者 → TPM |\n| `inbox/NOTICE` | 通知 | TPM → ALL |\n\n"
            "## 协作链路\n\n| 动作 | 发起方 → 接收方 | 通道 |\n|---|---|---|\n"
            "| 分配任务 | TPM → KIMI | inbox/TASK |\n| 提交报告 | KIMI → TPM | outbox/REPORT |\n",
            encoding="utf-8",
        )
        (cls.sandbox / "CHARTER.md").write_text(
            "# 宪章\n\n—\n所有任务必须通过文件传递！\n！\n", encoding="utf-8")
        cls.body_pr = cls.sandbox / "proactive.md"
        cls.body_pr.write_text(
            "# PROACTIVE_REPORT: idea\n\n**提交人**: KIMI\n**日期**: 2026-11-20\n\n建议增加导出\n",
            encoding="utf-8")
        cls.body_notice = cls.sandbox / "notice.md"
        cls.body_notice.write_text(
            "# NOTICE\n\n- **发布人**: TPM\n- **日期**: 2026-11-20\n- **目标受众**: ALL\n- **优先级**: P2\n内容\n",
            encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.sandbox, ignore_errors=True)

    def _run(self, *argv):
        """在沙箱 scripts 目录内运行 CLI，返回解析后的 JSON。"""
        r = self.subprocess.run(
            [sys.executable, *argv], cwd=self.sandbox / "scripts",
            capture_output=True, timeout=60, encoding="utf-8", errors="replace")
        try:
            return json.loads(r.stdout[r.stdout.find("{"):]) if r.stdout.strip() else {"error": r.stderr}
        except json.JSONDecodeError:
            return {"error": f"非 JSON 输出: {r.stdout[:200]} {r.stderr[:200]}"}

    def test_agent_proactive_report_accepted(self):
        out = self._run("agent.py", "KIMI", "new-proactive-report",
                        "--body", str(self.body_pr))
        self.assertNotIn("error", out, out.get("error"))
        self.assertTrue(any((self.sandbox / "outbox").glob("PROACTIVE_REPORT_*.md")),
                        "PROACTIVE_REPORT 未落盘")

    def test_tpm_notice_accepted(self):
        out = self._run("tpm.py", "TPM", "new-notice",
                        "--body", str(self.body_notice))
        self.assertNotIn("error", out, out.get("error"))
        self.assertTrue(any((self.sandbox / "inbox").glob("NOTICE_*.md")),
                        "NOTICE 未落盘")

    def test_tpm_only_task_rejected_for_agent(self):
        out = self._run("agent.py", "KIMI", "new-task",
                        "--body", str(self.body_notice))
        self.assertIn("error", out, "TASK（TPM 独占）必须被 agent.py 拒绝")

    def test_notice_rejected_for_agent(self):
        out = self._run("agent.py", "KIMI", "new-notice",
                        "--body", str(self.body_notice))
        self.assertIn("error", out, "NOTICE（TPM 独占）必须被 agent.py 拒绝")


if __name__ == "__main__":
    unittest.main(verbosity=2)
