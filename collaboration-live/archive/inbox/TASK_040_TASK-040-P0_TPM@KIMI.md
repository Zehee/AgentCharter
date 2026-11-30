# TASK_040: 执行层修复（脚本层 P0 批次）

- **分派人**: TPM
- **执行人**: KIMI
- **优先级**: P2
- **审查级别**: P2

## 目标

修复执行层 P0/P1 缺陷（审计基线 docs/deep-analysis-20261026.md）：

1. validate_all 契约错配（恒假通过）
2. validate-all.py / validate-file.py 传 str 崩溃
3. 命名正则拒绝连字符标识（TPM-PAIR/TRI-PAIR 全部 UNKNOWN）
4. UNKNOWN 文件内容免检
5. ACTIONS.md 解析写死中文表头
6. REPORT 交叉引用搜错目录
7. 多轮次文件对巡检不可见
8. Windows GBK 输出崩溃 / CLI 命令白名单

## 验收标准

- charterTool 三态可用；沙箱端到端 smoke 全通过
- validate-all 对 live 实例报出真实 pass/fail
- daily-check 输出审查覆盖率指标


> ✅ 已归档 2026-11-20
