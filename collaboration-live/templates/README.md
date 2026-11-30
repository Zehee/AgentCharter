# templates/ — 文件模板索引 | Template Index

> 15 个模板 = 框架提供的最大集合，不是必用清单。团队通常从 TASK / REPORT / REVIEW_REPORT 三个开始。
> The 15 templates are the framework's maximum set, not a checklist. Teams usually start with TASK / REPORT / REVIEW_REPORT.
>
> 只读基准：不修改本目录，缺陷通过 PROACTIVE_REPORT 反馈给 TPM。
> Read-only baseline: never modify this directory; report defects to the TPM via PROACTIVE_REPORT.

## 协作消息类 | Collaboration messages

| 模板 Template | 写入者 Writer | 位置 Location | 用途 Purpose |
|---|---|---|---|
| `TASK_NNN_DESC_author@recipient.md` | TPM | inbox/ | 任务分派 Task dispatch |
| `TASK_TEST_NNN_DESC_author@recipient.md` | TPM | inbox/ | 测试任务分派 Test dispatch |
| `REVISION_NNN_DATE_author@recipient.md` | TPM | inbox/ | 审查返工 Review rework |
| `REVIEW_TASK_NNN_author@recipient.md` | TPM | inbox/ | 审查委派（委派范式）Delegated review |
| `NOTICE_NNN_DESC_DATE_author@recipient.md` | TPM | inbox/ | 系统通知 Notice |
| `REPLY_NNN_DESC_DATE_author@recipient.md` | TPM | inbox/ | 处理回执 Receipt for proactive reports |
| `REPORT_NNN_DATE_author@recipient.md` | 执行者 Executor | outbox/ | 任务完成报告 Task completion report |
| `TEST_REPORT_NNN_DATE_author@recipient.md` | 测试员 Tester | outbox/ | 测试报告 Test report |
| `REVIEW_REPORT_NNN_DATE_author@recipient.md` | Reviewer | inbox/（自循环 self-loop）或 or outbox/（委派 delegated） | 审查结论 Review verdict |
| `PROACTIVE_REPORT_NNN_DESC_DATE_author@recipient.md` | 任何人 Anyone | outbox/ | 主动报告（阅后即焚）Proactive report |
| `BLOCKING_NNN_DATE_author@recipient.md` | 阻塞方 Blocker | outbox/ | 阻塞通知 Blocking notice |
| `BLOCKING_REPLY_NNN_DATE_author@recipient.md` | 解除方 Resolver | outbox/ | 阻塞解除 Unblock reply |

## 决策与记录类 | Decisions & records

| 模板 Template | 写入者 Writer | 位置 Location | 用途 Purpose |
|---|---|---|---|
| `DECISION_NNN_DATE_AUTHOR.md` | 人机结对 Human-AI pair | decisions/ | 决策记录（推理链原文）Decision record |
| `TODO_NNN_DESC_SOURCE.md` | TPM | todos/ | 排期事项 Backlog item |
| `LOG_ENTRY.md` | 每人 Everyone | logs/ | 操作日志格式 Operation log format |

## 命名速记 | Naming shorthand

- 段间 `_`、段内 `-`、双后缀 `author@recipient`；`NNN`=三位序号；`DATE`=`YYYYMMDD`
- Segments joined by `_`, hyphens within segments, dual suffix `author@recipient`; `NNN` = 3-digit sequence; `DATE` = `YYYYMMDD`
- 完整规则 Full rules: `../README.md` §三 / §3
