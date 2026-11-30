# AgentCharter

> 🗂️ 基于文件的 AI 多智能体协作框架 — 文件是唯一的通信渠道和审计线索。

## Project

- **概念**: 一种非侵入性的协作协议，通过 `collaboration/` 目录下的 Markdown 文件实现多 Agent（TPM + External Agent + Sub-Agent）之间的任务分发、报告、审查和归档。
- **技术栈**: Markdown（协议层） + Python 3（可选脚本层，`collaboration/scripts/`）
- **文档入口**: `collaboration/README.md`（框架规则）、`collaboration/TPM.md`（TPM 行为准则）

## Commands

本项目是纯文档/流程框架，没有构建/测试命令。可选命令（脚本层需 Python ≥ 3.10）：

> **前提**：创建类命令（new-*）要求 `collaboration/ACTIONS.md` 协作链路表已登记——框架原始副本的链路表为空，创建时会返回可操作的提示；校验/巡检/测试类命令无此前提。

```bash
# 校验 / 巡检 / 归档
python collaboration/scripts/validate-all.py          # 全量校验（退出码非 0 = 有问题）
python collaboration/scripts/daily-check.py           # 全量巡检 + 治理指标（审查覆盖率等）
python collaboration/scripts/agent.py <NAME>          # 外部 Agent 身份 + 巡检
python collaboration/scripts/tpm.py TPM               # TPM 全览巡检

# 创建文件（body 模式：markdown 正文走 stdin 或 --body 文件）
printf '%s' "$BODY" | python collaboration/scripts/new-task.py TPM
python collaboration/scripts/new-report.py <AGENT> --ref <NNN> --body report.md

# 统一入口 charterTool（三态：巡检 / 命令 / 创建；需在 scripts 目录内运行）
cd collaboration/scripts && python -c "import json; from _common import charterTool; print(json.dumps(charterTool('TPM','validate-all'), ensure_ascii=False, indent=2))"

# 翻译引擎（中文源 → 英文版；需 LLM_API_KEY）
python collaboration/scripts/translate-en.py --all          # 全量翻译
python collaboration/scripts/translate-en.py --check        # 仅检测
python collaboration/scripts/translate-en.py --files README.md  # 指定文件

# 查看所有脚本
ls collaboration/scripts/*.py | grep -v __pycache__ | grep -v _common
```

## Architecture

| 路径 | 职责 |
|------|------|
| `collaboration/README.md` | 框架规则 — 所有 Agent 的入门读物 |
| `collaboration/TPM.md` | TPM 角色行为准则与全权限清单 |
| `collaboration/CHARTER.md` | 项目级协作宪章（TPM 初始化时填写） |
| `collaboration/PROJECT.md` | 项目名称、技术栈、团队成员、构建命令 |
| `collaboration/ACTIONS.md` | 协作链路表 — 谁向谁通过什么通道传递什么 |
| `collaboration/REGISTER.md` | 新 Agent 入职登记表 |
| `collaboration/dashboard.md` | TPM 维护的项目进度报告 |
| `collaboration/inbox/` | TPM 写入 TASK / REVISION / REVIEW_TASK / NOTICE / REPLY |
| `collaboration/outbox/` | Agent 写入 REPORT / REVIEW_REPORT（委派范式）/ PROACTIVE_REPORT / BLOCKING |
| `collaboration/templates/` | 所有文件类型（TASK, REPORT, REVIEW, DECISION 等）的 Markdown 模板 |
| `collaboration/scripts/` | Python CLI 工具：创建文件、校验、归档 |
| `collaboration/archive/` | 已完成文件链归档（受 Git 跟踪） |
| `collaboration/context/` | Sub-Agent 上下文记忆 |
| `collaboration/logs/` | 工作日志 |
| `collaboration/todos/` | 排期事项 |
| `collaboration/decisions/` | DECISION 决策记录 |
| `collaboration/review-guide.md` | 三种审查范式参考（TPM 决策用） |
| `collaboration_en/` | 英文镜像（CI 自动翻译生成） |
| `collaboration-live/` | 本项目自举实例 — 真实协作记录，对社区开放 |
| `docs/` | 深度分析与迭代账本（`iteration-ledger.md`） |
| `practices/` | 实践配置示例（如 wolf-judge） |
| `extras/` | 附加工具（如 changelog-automation） |

## Conventions

- **文件即契约** — 所有任务、报告、审查、阻塞必须通过文件传递，不得口头约定。
- **增量文件链** — 不修改、不覆盖他人文件。状态流转靠新文件串联：TASK_NNN → REPORT_NNN → REVIEW_REPORT_NNN → REPORT_NNN_R1 → ...
- **命名规范**: 段间 `_`、段内 `-`、双后缀 `author@recipient`，通用形如 `{TYPE}_{NNN}[_DESC][_R#]_[DATE]_author@recipient.md`（完整规则见 `collaboration/README.md` §三；标识一律大写，允许段内连字符如 `TPM-PAIR`）
- **Git 独占**: 仅 TPM 可执行 git 命令，其他 Agent 严禁（一刀切，无白名单）。
- **TASK 先行**: 任何工作（包括 TPM 自己的文档修改）必须先建 TASK，完成后写 REPORT。
- **并发安全**: 每个 Agent 写在独立命名空间下，不存在文件覆盖或追加。
- **人机结对**: TPM 和 External Agent 默认是「人类+AI 在同一对话中协作」，Sub-Agent 是纯 AI。
- **巡检**: TPM 完成一项任务后自动检查 outbox/ 新 REPORT → 审查 → 决策 → 归档 → 分配新任务。
- **讨论闭环五步**: 总结→确认→写 DECISION→派生 TASK→执行并写 REPORT。确认步骤不可跳过。

## Notes

<!-- 快速笔记区，由 Agent 在对话中追加 -->

- 2026-11-20: 脚本层完成执行层修复批次（validate 契约/命名正则双语解析/自增编号注册等），回归基线是 `python -m unittest discover -s tests`（15 用例，含三副本同步检查）。改脚本必须同步三副本并跑绿测试。
- 2026-11-20: live 实例第一条端到端闭合链已归档：TASK_040 → REPORT_040 → REVIEW_REPORT_040(ACCEPT)。治理指标见 `collaboration-live/dashboard.md`，迭代账本见 `docs/iteration-ledger.md`。
- 2026-11-20: 审计基线 `docs/deep-analysis-20261026.md` §1-§9 已全部处置（91 轮迭代，见账本）；v3.4.2 已定版待 commit（6 批计划在账本）。框架副本 `collaboration-live/README.md`/`TPM.md` 有同步守卫，勿手改后不同步。
- 2026-11-28: R101 修复翻译引擎增量误报：`translate-en.py` 以 `.translation-state.json`（随 CI 提交）记录「上次翻译时源哈希」，`--check` 结果可信、CI 不再每次全量重译；`translate_file` 拒写 `[TODO: translate]` 输出。测试基线 45 用例，改脚本必须同步三副本并跑绿测试。
