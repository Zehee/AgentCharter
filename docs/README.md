# docs/ — 元文档索引

> 本目录存放框架自身的分析、审计与迭代文档。框架规则本体在 `collaboration/`。

## 活跃文档（持续维护）

| 文档 | 定位 |
|------|------|
| [iteration-ledger.md](./iteration-ledger.md) | **迭代账本** — 架构师视角的持续改进轮次记录（R1 起），当前执行的改进主线 |
| [deep-analysis-20261026.md](./deep-analysis-20261026.md) | **执行层审计基线（已处置完毕，见文首注记）** — P0-P2 问题清单，迭代账本的输入 |

## 历史快照（2026-06-09 系列，保留供追溯）

| 文档 | 定位 |
|------|------|
| deep-analysis-20260609.md | 早期深度分析（设计层） |
| deep-dive-20260609.md / _en | 与 DeepSeek 的 21 轮深潜对话记录 |
| evaluation-20260609.md | 优缺点系统性评价（含"降维"论断） |
| feedback-deepseek-20260609.md | DeepSeek 反馈 |
| governance-sharding-20260609.md | 规则治理的分片/压缩策略分析 |
| management-plan-20260609.md | 三阶段管理计划（其 8 项建议落地状态见 deep-analysis-20261026 §七） |
| decision-protocol.md | DECISION 机制的可选完整规范（与 collaboration/README.md §六 配套） |

> 历史快照反映当时状态，不代表当前实现。以 `collaboration/README.md`（框架规则）与 CHANGELOG 为准。

## 相关工具

- `extras/changelog-automation/generate.py` — 基于 git log 生成 Keep a Changelog 草稿（已实测可用；关键词自动分类精度有限，产出需人工整理；独立工具，未接入 CI）
- `tests/test_scripts.py` — 脚本层回归测试（`python -m unittest discover -s tests`，含三副本同步守卫）
