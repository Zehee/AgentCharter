# PROJECT: AgentCharter

> 本文件由 TPM 维护。记录项目基本信息、团队成员、技术栈和构建命令。
> 通用协作框架见 `README.md`。
> 配置示例可在 AgentCharter 仓库的 `practices/` 目录中查看。

---

## 项目信息

- **名称**: AgentCharter
- **版本**: v3.4.2（运行时版本见 `collaboration/README.md`）
- **技术栈**: Markdown（协议层） / Python 3.10+（可选脚本层，零第三方依赖）

## 团队成员

| 角色 | 标识 | 类型 | 说明 |
|------|------|------|------|
| TPM | TPM-PAIR（链路标识 `TPM`） | Native Host | zehee 人机结对：人类所有者 + TPM AI 伙伴。唯一 Git 权限 |
| External Agent | KIMI | 人机结对 | 编码实现、脚本开发、深度分析（REPORT/PROACTIVE_REPORT 作者） |
| External Agent | KIMI-PAIR | 人机结对 | 设计提案与决策参与（见 DECISION_019） |
| 会话标识 | TRI-PAIR | 三方结对 | zehee + TPM-AI + KIMI-AI 联合决策记录（见 DECISION_021/025） |

> 新成员入职后由 TPM 更新本表。入职登记见 `REGISTER.md`。

## 构建命令

| 类型 | 命令 |
|------|------|
| 语法检查 | `python -m compileall -q collaboration/scripts` |
| 回归测试 | `python -m unittest discover -s tests`（31 用例，含三副本同步守卫） |
| 全量校验 | `python collaboration/scripts/validate-all.py`（退出码 0 = 通过） |
| 日常巡检 | `python collaboration/scripts/daily-check.py`（含治理指标） |
| 翻译 | `python collaboration/scripts/translate-en.py --all`（需 LLM_API_KEY） |

## 模板注册表

> 声明本项目实际启用的文件模板（审计建议 008）。框架全集见 `collaboration/templates/README.md`。

- **全部配置可用**：15 类模板均已在 `ACTIONS.md` 通道类型表登记
- **实例高频使用**：TASK、REPORT、REVIEW_REPORT、PROACTIVE_REPORT、DECISION、TODO
- **已配置未使用**：REVISION、BLOCKING、BLOCKING_REPLY、NOTICE、REPLY、TASK_TEST、TEST_REPORT（按需启用，零使用不视为缺陷）

## 项目特定规则

1. **中文为唯一源**: 只编辑 `README.md` 与 `collaboration/`；英文版（`README_EN.md`、`collaboration_en/`）由 CI 翻译生成，不手改。
2. **三副本同步纪律**: 脚本层修复先落 `collaboration/scripts/`，再同步到 `collaboration_en/scripts/` 与 `collaboration-live/scripts/`。
3. **审计目录入库**: `archive/`、`decisions/` 纳入 Git 跟踪；运行时目录（inbox/outbox/logs/context/todos）不入库。
4. **治理指标可见**: 每次巡检输出审查覆盖率；低于 1.0 时 TPM 需在 dashboard 说明改进计划。
