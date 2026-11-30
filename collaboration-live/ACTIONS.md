# 协作链路表

> 此文件由 TPM 维护。其他人只读。

每行定义一条协作通道：谁通过什么方式向谁传递什么。

---

## 通道类型

| 通道 | 用途 | 方向 |
|------|------|------|
| `inbox/TASK` | 任务分派 | TPM → 执行者 |
| `inbox/TASK_TEST` | 测试分派 | TPM → 测试员 |
| `inbox/REVISION` | 审查返工 | TPM → 执行者 |
| `inbox/REVIEW_TASK` | 审查委派（委派范式） | TPM → Reviewer |
| `inbox/REVIEW_REPORT` | 审查结论（自循环范式） | Reviewer → 执行者 |
| `inbox/NOTICE` | 通知 | TPM → 全员 |
| `outbox/REPORT` | 任务完成报告 | 执行者 → TPM |
| `outbox/REPORT_R1` | 修复报告 | 执行者 → Reviewer |
| `outbox/TEST_REPORT` | 测试完成报告 | 测试员 → TPM |
| `outbox/PROACTIVE_REPORT` | 主动报告（无 TASK） | 任何人 → TPM |
| `outbox/REVIEW_REPORT` | 审查结论（委派范式） | Reviewer → TPM |
| `outbox/BLOCKING` | 阻塞通知 | 任何人 → 被阻塞方 |
| `outbox/BLOCKING_REPLY` | 阻塞解除回复 | 被阻塞方 → 阻塞方 |

> `decisions/DECISION` 不是协作通道（非 Agent 间消息），由人机结对直接写入 decisions/ 存档，见 `README.md` §六。

## 状态流转

```
TASK → REPORT → REVIEW_REPORT → REVISION → REPORT_R1 → REVIEW_REPORT_R1 → ...
  ↓        ↓          ↓            ↓          ↓              ↓
P0 ── TPM 直接 commit    │            │          │              │
P1 ── reviewer 审摘要    │            │          │              │
P2/P3 ── reviewer 审源码 │            │          │              │
                         ↓            │          │              │
                   ACCEPT ────────────┴──────────┴──────────────┘
```

## 协作链路

| 动作 | 发起方 → 接收方 | 通道 |
|------|----------------|------|
| 分配任务 | TPM → KIMI | inbox/TASK |
| 提交报告 | KIMI → TPM | outbox/REPORT |
| 审查返工 | TPM → KIMI | inbox/REVISION |
| 自循环审查 | KIMI → KIMI | inbox/REVIEW_REPORT |
| 提交主动报告 | KIMI → TPM | outbox/PROACTIVE_REPORT |
| 阻塞通知 | KIMI → TPM | outbox/BLOCKING |
| 阻塞回复 | TPM → KIMI | outbox/BLOCKING_REPLY |
| 委派审查 | TPM → KIMI | inbox/REVIEW_TASK |
| 提交审查报告 | KIMI → TPM | outbox/REVIEW_REPORT |
