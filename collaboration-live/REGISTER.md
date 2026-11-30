# 入职登记表 — AgentCharter 自举实例

> 在此之前，请确认你已读完 `README.md` 理解了 AgentCharter 的框架规则。本文件只是入职表单。
> 新人按模板完成问答写入下表，TPM 确认后移入 `ACTIONS.md`。

---

## 已入职成员

| 标识 | 角色 | 入职日期 | 状态 |
|------|------|----------|------|
| TPM-PAIR | TPM（zehee 人机结对） | 2026-06-09（实例初始化） | ✅ 在职 |
| KIMI | External Agent | 2026-06-09 | ✅ 在职 |
| KIMI-PAIR | External Agent（人机结对） | 2026-06-10 | ✅ 在职 |
| TRI-PAIR | 三方结对会话标识 | 2026-06-10 | ✅ 会话制（非独立成员） |

## 入职动作表（当前生效链路 → 见 ACTIONS.md）

| 动作 | 发起方 → 接收方 | 通道 |
|------|----------------|------|
| 分配任务 | TPM → KIMI | inbox/TASK |
| 提交报告 | KIMI → TPM | outbox/REPORT |
| 自循环审查 | KIMI → KIMI | inbox/REVIEW_REPORT |
| 委派审查 | TPM → KIMI | inbox/REVIEW_TASK |
| 提交审查报告 | KIMI → TPM | outbox/REVIEW_REPORT（委派） |
| 主动报告 | KIMI → TPM | outbox/PROACTIVE_REPORT |
| 阻塞通知 | KIMI → TPM | outbox/BLOCKING |
| 阻塞回复 | TPM → KIMI | outbox/BLOCKING_REPLY |
| 决策记录 | TPM-PAIR / KIMI-PAIR / TRI-PAIR | decisions/ |

---

## 新人入职指南（简版）

完整问答流程见 `collaboration/README.md` §十一 与框架模板 `collaboration/REGISTER.md`。要点：

1. 向开发者确认角色 → 写首条日志到 `logs/{标识}-log.md`
2. 逐项确认动作（谁分派任务给你 / 你向谁交报告）→ 写入上方动作表
3. TPM 确认后同步到 `ACTIONS.md` → 入职完成
