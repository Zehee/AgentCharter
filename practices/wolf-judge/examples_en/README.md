# wolf-judge Case File Index

> 5-person team · Tauri + Rust + Vue 3 · 120+ tasks closed
> This page indexes every collaboration file in `examples_en/`, organized by type and lifecycle.
>
> [中文](../examples/README.md) · [English](./README.md)

---

## 1. By File Type

### Task Dispatch (inbox/)

| File | Type | Description | Executor |
|------|------|-------------|----------|
| [TASK_113_AUDIT-LOG-BACKEND.md](./TASK_113_AUDIT-LOG-BACKEND.md) | TASK | Backend audit log development | Peter |

### Execution Reports (outbox/)

| File | Type | Description | Author |
|------|------|-------------|--------|
| [REPORT_113_20260604_PETER.md](./REPORT_113_20260604_PETER.md) | REPORT | TASK_113 execution report | Peter |
| [PROACTIVE_REPORT_001_20260604_BUDDY.md](./PROACTIVE_REPORT_001_20260604_BUDDY.md) | PROACTIVE_REPORT | Finding from manual testing | Buddy |
| [BLOCKING_043_20260528_FLASH.md](./BLOCKING_043_20260528_FLASH.md) | BLOCKING | Cross-module blocking notice | Flash |
| [PATROL_LOG_FLASH_20260610.md](./PATROL_LOG_FLASH_20260610.md) | PATROL_LOG | External Agent patrol log | Flash |

### Review Report

| File | Type | Description | Reviewer |
|------|------|-------------|----------|
| [REVIEW_REPORT_113_20260604_JIM.md](./REVIEW_REPORT_113_20260604_JIM.md) | REVIEW_REPORT | TASK_113 review verdict | Jim |

> ℹ️ Historical note: at the time wolf-judge ran, REVIEW_REPORTs were stored in a dedicated `reviews/` directory. Since v3.3.0 that directory is abolished — REVIEW_REPORTs go to `inbox/` (self-loop paradigm) or `outbox/` (delegated paradigm).

### Decisions & Upgrades

| File | Type | Description |
|------|------|-------------|
| [UPGRADE_REPORT_v3.3.0.md](./UPGRADE_REPORT_v3.3.0.md) | UPGRADE_REPORT | Full v3.2→v3.3 upgrade chain |

### Project Infrastructure

| File | Type | Description |
|------|------|-------------|
| [ACTIONS.md](./ACTIONS.md) | Collaboration link table | Full 5-person team link table |
| [PROJECT.md](./PROJECT.md) | Project config | Stack, members, rules |
| [dashboard.md](./dashboard.md) | Progress report | Human-facing progress |
| [NOTICE_005_REVIEW-FLOW-V3_ALL.md](./NOTICE_005_REVIEW-FLOW-V3_ALL.md) | NOTICE | Review-flow V3 announcement |

---

## 2. By Task Lifecycle

```
TASK_113 → REPORT_113 → REVIEW_REPORT_113 → ACCEPTED
     ↑          ↑              ↑
   Peter     Peter+Jim        Jim
```

Full chain trace: [wolf-judge README](../README_en.md) §3.2.

---

## 3. Filename Convention Examples

> ℹ️ The example files were created before v3.3.0 and follow the pre-dual-suffix convention (`TYPE_NNN_DATE_AUTHOR`). The current spec appends a dual suffix `author@recipient` — e.g. `REPORT_113_20260604_PETER@KIMI.md`. Historical files are kept verbatim.

| Type | Example filename (as archived) | Convention at the time |
|------|-------------------------------|------------------------|
| TASK | `TASK_113_AUDIT-LOG-BACKEND.md` | TASK_NNN_DESC |
| REPORT | `REPORT_113_20260604_PETER.md` | ✅ REPORT_NNN_DATE_AUTHOR |
| REVIEW_REPORT | `REVIEW_REPORT_113_20260604_JIM.md` | ✅ REVIEW_REPORT_NNN_DATE_AUTHOR |
| BLOCKING | `BLOCKING_043_20260528_FLASH.md` | ✅ BLOCKING_NNN_DATE_TARGET |
| PROACTIVE_REPORT | `PROACTIVE_REPORT_001_20260604_BUDDY.md` | ✅ PROACTIVE_REPORT_NNN_DESC_DATE_AUTHOR |
