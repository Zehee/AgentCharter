# Review Paradigm Reference

> This document is for TPM decision-making. Other roles don't need to read it.
> Default paradigm: self-loop review.
> The current project paradigm is specified by the TPM in `CHARTER.md`.

---

## Quick Comparison

| Dimension | TPM direct review | Delegated review | Self-loop review (default) |
|------|-------------|---------|----------------|
| **Team fit** | 1-2 people, no dedicated reviewer | Has a dedicated reviewer | Trust-based teams |
| **TPM involvement** | 🔴 High (reads all code) | 🟡 Medium (creates REVIEW_TASK + reads REVIEW_REPORT + writes REVISION) | 🟢 Low (spot-checks per P0-P3) |
| **Review latency** | Low (direct) | High (TPM relays) | Low (reviewer ↔ coder direct) |
| **File flow** | REPORT → outbox / REVISION → inbox | REVIEW_TASK → inbox / REVIEW_REPORT → outbox | REVIEW_REPORT → inbox |
| **Strength** | Highest quality, no information loss | Shares TPM review load | Most efficient; TPM makes only key decisions |
| **Weakness** | High TPM cost, doesn't scale | Dispatch overhead; reviewer reports may need TPM re-check | Requires a culture of trust |

---

## Paradigm 1: TPM Direct Review

```
TPM ── TASK ──→ inbox → coder → REPORT → outbox ──→ TPM
  ↑                                                     │
  └────────────── REVISION ←──── inbox ←────────────────┘
```

**When to use**
- Team of 1-2, no dedicated reviewer
- Small code volume; the TPM can review everything
- Extremely high quality bar; no information loss tolerated

**File roles**

| File | Location | Writer | Reader |
|------|------|------|------|
| TASK | inbox/ | TPM | coder |
| REPORT | outbox/ | coder | TPM |
| REVISION | inbox/ | TPM | coder |

**Flow**
1. TPM creates TASK → inbox/
2. coder picks up → codes → writes REPORT → outbox/
3. TPM reviews the REPORT directly
4. Problems found → TPM writes REVISION → inbox/
5. coder fixes → writes REPORT_R1 → outbox/
6. Loop until the TPM ACCEPTs → commit → archive

---

## Paradigm 2: Delegated Review

```
TPM ── TASK ─────────→ inbox → coder → REPORT → outbox ──→ TPM
                                    ↑                         │
                                    │                    REVIEW_TASK
                                    │                         ↓
                                    │                    inbox → reviewer
                                    │                         │
                                    └──── REVIEW_REPORT ←─────┘
                                               │
                                    REVISION ←─┘ (when the TPM intervenes)
```

**When to use**
- A dedicated reviewer exists, but needs explicit TPM delegation
- The TPM wants to control review pace and scope
- The reviewer is unfamiliar with the project and needs the TPM to set review focus

**File roles**

| File | Location | Writer | Reader |
|------|------|------|------|
| TASK | inbox/ | TPM | coder |
| REPORT | outbox/ | coder | TPM + reviewer |
| REVIEW_TASK | inbox/ | TPM | reviewer |
| REVIEW_REPORT | outbox/ | reviewer | TPM |
| REVISION | inbox/ | TPM | coder |

**Flow**
1. TPM creates TASK → inbox/
2. coder picks up → codes → writes REPORT → outbox/
3. TPM reads REPORT → creates REVIEW_TASK → inbox/
4. reviewer picks up REVIEW_TASK → reads REPORT → writes REVIEW_REPORT → outbox/
5. TPM reads REVIEW_REPORT
6. Fixes needed → TPM writes REVISION → inbox/
7. coder fixes → writes REPORT_R1 → outbox/
8. Loop until the TPM ACCEPTs → commit → archive

---

## Paradigm 3: Self-Loop Review (default)

```
                                          self-loop
TPM ── TASK(reviewer+tier) ──→ inbox → coder → REPORT → outbox
                               ↑                         │
                               │                 reviewer reads
                               │                         │
                               │                 REVIEW_REPORT
                               │                         │
                               └──── coder → REPORT_R1 ──┘ (loop until ACCEPT)
                                                         │
                                     TPM sets involvement depth per P0-P3
```

**When to use**
- Trust-based teams; reviewer and coder can self-organize
- The TPM needs to shed load and make only key decisions
- Large projects where the TPM can't review all code

**File roles**

| File | Location | Writer | Reader |
|------|------|------|------|
| TASK | inbox/ | TPM | coder + reviewer |
| REPORT | outbox/ | coder | reviewer |
| REVIEW_REPORT | inbox/ | reviewer | coder + TPM |

**Flow**
1. TPM creates TASK (with reviewer and P0-P3 tier) → inbox/
2. coder picks up → codes → writes REPORT → outbox/
3. reviewer patrols outbox/ proactively → reads REPORT → writes REVIEW_REPORT → inbox/
4. coder reads REVIEW_REPORT → fixes → writes REPORT_R1 → outbox/
5. reviewer reads REPORT_R1 → writes REVIEW_REPORT_R1 → inbox/
6. Loop until the reviewer writes "✅ ACCEPT" in the REVIEW_REPORT
7. The TPM sets involvement depth per P0-P3:
   - P0: commit directly
   - P1: review the summary
   - P2/P3: review the source
8. TPM decides → commit → archive

**Key rules**
- The reviewer-coder self-loop **bypasses the TPM relay**
- The TPM steps in only at loop end, per tier
- If the reviewer finds a major problem, they mark 🔴 in the REVIEW_REPORT for TPM priority review
