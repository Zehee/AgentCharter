<!--
  文件类型: 决策记录 (Decision)
  作者: 人机结对 Agent (TPM 或 External Agent 的 AI 部分)
  用途: 记录人机结对讨论中产生的重要决策，保留推理链和审计证据
  创建时机: AI 在对话中识别到人类确认的决策信号时自动提取；或人类主动说"记录这个决策"
  命名规范: DECISION_NNN_DATE_AUTHOR.md
    - NNN: 顺序编号（与任务编号独立）
    - DATE: 决策日期 YYYYMMDD
    - AUTHOR: 结对标识（大写）
-->
<!-- 🌐 Purpose(EN): Human-AI pair decision record (→ decisions/) -->

# DECISION_{{NNN}}: {{title}}

> **文件名**: `DECISION_{{NNN}}_{{DATE}}_{{author}}.md`
> **存放位置**: `decisions/`
> **命名约束**: 段间 `_`，段内 `-`。`NNN`=顺序编号，`DATE`=决策日期 `YYYYMMDD`，`AUTHOR`=结对标识（大写）

**结对**: {{pair}}
**时间**: {{DATE}}
**关联主动报告**: {{ref_nnn}}

---

## 决策

> 一句话：决定做什么。

## 推理链

> 列出可选方案、排除理由、最终选择的原因。

## 影响范围

> 哪些文件/流程/角色会受到影响。

## 最终产物

> **最终产物只有 TASK 和 TODO**（见 README §六）。把本决策落到可追溯的载体：
> - 派生 TASK → 写 `TASK_NNN_DESC_author@recipient.md` 放 inbox/，编号填入下方
> - 暂缓事项 → 写 `TODO_NNN_DESC_SOURCE.md` 放 todos/，编号填入下方
> - 确实无需新载体时，必须在此显式写明理由——**禁止留空**

> - [ ] TASK_NNN / TODO_NNN：
> - [ ] 或说明为何无需新载体：
