# AgentCharter 深度分析报告

> 分析日期：2026-10-26 · 分析对象：`Zehee/AgentCharter` @ `f97de47`（tag `v3.4.1`）
> 方法：全量通读规范层 + **实跑脚本层** + **用框架自带工具校验框架自己的实战实例** + 三路并行子审计交叉验证
> 与既有文档的关系：`docs/deep-analysis-20260609.md`、`docs/evaluation-20260609.md`、`docs/deep-dive-20260609.md` 全部停留在**设计层**；本报告是第一次**执行层**验证，结论不重复于既往文档
>
> ✅ **处置状态（2026-11-20，TPM 批注）**：本报告的全部 P0、P1 与绝大多数 P2 已在迭代 R1-R14 中修复并有回归测试覆盖（见 `iteration-ledger.md` 与 CHANGELOG `[3.4.2]`）。§三 证据层缺口（live 实例体制文件、端到端链）已由样板兑现补齐（第一条完整链：TASK_040 → REPORT_040 → REVIEW_REPORT_040 ACCEPT）。遗留：英文版模板/脚本维持 copy 策略（设计裁断，见 ledger R6）；CI 翻译需配置 `LLM_API_KEY`。本报告保留为审计基线，问题清单不再逐条更新。

---

## 〇、一句话结论

**设计层是同类项目里少见的成熟度，执行层却大面积失效，证据层对外宣称失真。**

AgentCharter 把「协作协议」从代码里拿出来变成可读可改的 Markdown，这个选择是对的且有真实差异化；但它把全部约束寄托在「Agent 会读并遵守协议」这一信任假设上，**却没有配套的执行器**。结果是：规范写得越细，失效时反差越大。

> 最尖锐的一处反证：框架派出的 Coding Agent 在 `REPORT_037` 中报告「13 个问题全部确认修复 ✅」，而实测 `validate-all.py` **至今仍然崩溃**。

---

## 一、设计层：这个项目真正在做什么

### 1.1 三层结构与各自的成熟度

| 层 | 位置 | 内容 | 成熟度 |
|---|---|---|---|
| 协议层 | `collaboration/*.md` | 13 章规则 + 15 个模板 + 宪章/链路表/看板 | **高**，自洽、面向 Agent 而非人类营销语言 |
| 工具层 | `collaboration/scripts/` | 27 个 `.py`，零第三方依赖，约 4600 行 | **中**，结构干净但关键路径断裂 |
| 证据层 | `collaboration-live/` | 154 个受版本控制的协作文件 | **低**，未启用模板 + 链路从未闭合 |

### 1.2 三个真正有认知含量的设计

1. **增量文件链 = 只追加 = 天然不可否认。**
   状态流转不靠改同一个文件，而是靠 `TASK_NNN → REPORT_NNN → REVIEW_REPORT_NNN → REPORT_NNN_R1` 一串增量文件。配合写域隔离（`inbox/` TPM 独占、`outbox/` 执行者独占、`logs/` 每人独占、`ACTIONS.md`/`dashboard.md`/`todos/` 仅 TPM），**文件冲突在设计层就被消除了**，而不是靠锁。这是本项目最扎实的一块。

2. **把「人机结对」提升为一等公民。**
   TPM 与 External Agent 默认是「人 + AI 在同一对话中协作」的复合体，Sub-Agent 是纯 AI。这个区分抓住了现实：多数团队里 TPM 其实是「一个人 + 一个模型」，把它叫 AI 角色会掩盖真实协作形态。配套的 `DECISION` 机制更进一步——明确区分「讨论」与「决策」（**有选项被排除、有选择被做出**），同类框架几乎没有做到这一层。

3. **升级 = 文件 diff + 建 TASK。**
   无包管理、无迁移脚本、位置无关（`collaboration/` 可放 NAS/服务器）。README §十三 把「框架规范 vs 项目实例」分成「可合并更新 / 绝不能覆盖」两类，这个区分很务实。

### 1.3 相对竞品的真实位置

`MCP` 教 Agent 用工具，`AutoGen/CrewAI` 组 Agent 互相说话，**AgentCharter 组的是「工队」并把工头随时能翻的账本做成了文件**。它的差异化不在功能（这些能力别的框架也能做），而在**治理成本**：改一行 Markdown 就能改协作链路，不需要改框架 API。

### 1.4 外部协作体验做得好

`CONTRIBUTING.md`、PR 模板、Issue 模板都**协议感知**——明确要求「涉及 `collaboration/` 文件时，语言面向 Agent 读者」「模板修改不破坏下游文件格式（占位符一致、命名规范一致）」。这对一个「非标准协议」项目是关键的，外部贡献者不会因为不知道规则而破坏规则。

---

## 二、执行层：约束写在文件里，但没有执行器

### 2.1 P0 — 校验器恒定「假通过」

框架唯一被文档化、被 `AGENTS.md` 反复推荐的自检入口：

```python
from _common import charterTool
charterTool('TPM', 'validate-all')
```

在实战实例上实跑，结果是：

```json
{"result": "✅ 全量校验完成",
 "summary": {"total": 0, "passed": 0, "failed": 0},
 "details": [..., {"file_type": "UNKNOWN", "name_valid": false,
                   "name_error": "Filename does not match any known pattern: 'DECISION_018_20260609_TPM-PAIR.md'"}, ...]}
```

**8 个文件全部命名不合规，工具报「全量校验完成」、0 失败。**

根因是一个契约错配：
- `lib/validate.py:199-225` 的 `validate_all()` 返回 **list**；
- `_common.py:635-639` 与 `validate-all.py:58-62` 都按 **dict + `summary` 键**消费，`if "summary" in result` 对 list 做的是**成员判断**，恒为 `False`；
- 于是 `total_failed` 永远递增不到 0 以上，`result` 永远取 `"✅ 全量校验完成"`。

**影响**：TPM 的整个判断链建立在这个信号上。「没有文件 = 没有发生」在规则层成立，在**校验层失效**。

### 2.2 P0 — 两个官方 CLI 直接崩溃

```bash
python collaboration/scripts/validate-all.py
# AttributeError: 'str' object has no attribute 'is_dir'   (validate-all.py:58 传 str，lib/validate.py:215 调 .is_dir())
python collaboration/scripts/validate-file.py
# AttributeError: 'str' object has no attribute 'name'
```

`validate-all.py:14-16` 专门写了 Windows GBK 编码修复，说明作者踩过 Windows 坑，但**函数签名仍按 `str` 写**。

> 讽刺的是，这个 P0 **早就被记录在案**：`collaboration-live/archive/outbox/REPORT_039_20260613_KIMI@TPM.md:80` 写着「validate-all.py 会触发 AttributeError…修复建议另建 TASK」。**记录了，没修。**

### 2.3 P0 — 文档化的唯一入口不可用

`AGENTS.md:17` 的写法在仓库根目录直接 `ModuleNotFoundError: No module named '_common'`；在 `scripts/` 目录里 `print` 结果则抛 `UnicodeEncodeError: 'gbk' codec can't encode character '\u2705'`——因为 `charterTool` 自身不做 `stdout.reconfigure`，而所有 CLI 包装器都做了。

`AGENTS.md:22-24` 的三条 CLI 示例（`new-task.py TPM <DESC> <ASSIGNEE>` 等）同样失效：位置参数被静默忽略，脚本转去读 stdin，然后报「body 为空」。**用户按文档操作必失败且无提示。**

### 2.4 P0 — `ACTIONS.md` 解析写死中文，英文版整体不可用

`lib/actions.py:110,115,118` 按中文表头 `["通道","用途","方向"]`、`["动作","发起方","接收方","通道"]` 和精确标题 `"## 协作链路"` 解析。而 `collaboration_en/ACTIONS.md` 表头是 `| Channel | Purpose | Direction |` → 实测 `channels=0, links=0, agents=[]`，`validate_agent('KIMI')` 返回 `None`。

更严重的是：**中文主副本 `collaboration/ACTIONS.md:33-35` 的「协作链路」表是空的**（`| | | |`）→ 主副本的创建态同样对真实 Agent 全废。**只有 `collaboration-live/ACTIONS.md` 的表是填好的**——也就是说，能跑通的只有实战实例，而实战实例恰好不在任何 CI 路径里。

### 2.5 P0 — 命名正则与真实命名互斥，且「不认识 = 内容免检」

`lib/naming.py:19` 的 `^DECISION_\d{3}_\d{8}_[A-Z]+\.md$` 不接受连字符标识，于是实战实例的真实命名 `DECISION_018_20260609_TPM-PAIR.md` **25/25 全部判 UNKNOWN**。全实例 98 份消息文件中 **55 份命名不合规**。

更要命的是 `lib/validate.py:255-257`：**只有文件名被识别时才跑内容与交叉引用校验**。于是「命名不合规」直接等于「内容免检」——违规文件反而绕过了全部检查。

### 2.6 P1 — 生成器与校验器自相矛盾

| 问题 | 证据 | 后果 |
|---|---|---|
| TODO 命名两段 vs 一段 | `lib/naming.py:178` 产出 `TODO_001_DESC.md`；`:29` 正则要求 `TODO_NNN_DESC_SOURCE.md` | 创建即不合规（实测 UNKNOWN） |
| 大小写不校验 | `classify`/`validate_name` 全用 `re.IGNORECASE` | `task_042_x_kimi@tpm.md` 判合法，而规范写明「标识一律大写」 |
| 日期不校验日历 | 正则只验 `\d{8}` 位数 | `20261345` 判合法 |
| 真实日志名不被识别 | 规范写 `{标识}-log.md`，正则只认 `LOG_ENTRY.md` | `kimi-log.md` / `tpm-log.md` → UNKNOWN |
| REPORT 交叉引用搜错目录 | `lib/validate.py:85-98` 搜 `inbox`/`archive/inbox`，而 REPORT 落在 `outbox/` | 任何 `REPORT_NNN` 引用恒判缺失 |
| `REPORT_NNN_R1` 对巡检不可见 | `lib/patrol.py:114` 正则缺 `(_R\d+)?` | 多轮报告在巡检中静默丢失 |
| 归档判定写死中文 | `_common.py:685` 匹配字面量 `"> ✅ 已读 BY"` | 英文版归档命令永远「无可归档文件」 |

### 2.7 P1 — Windows 中文环境下输出乱码

子进程被强制 UTF-8（`validate-all.py:14-16`），父进程却用系统 locale 解码（`agent.py:83`、`tpm.py:76`）→ cp936 下解码 UTF-8 字节会失败。实测 `charterTool('TPM')` 在中文控制台输出为 `inbox ���� 0 ���ļ�������`。

---

## 三、证据层：对外宣称的「真实证据」经不起自己的校验

### 3.1 `collaboration-live/` 的体制文件是**未填写的空白模板**

哈希比对结果：

| 文件 | `collaboration/` | `collaboration-live/` | 结论 |
|---|---|---|---|
| `README.md` | `065AAB21` | `065AAB21` | **逐字节相同** |
| `TPM.md` | `7B94E1A8` | `7B94E1A8` | **逐字节相同** |
| `CHARTER.md` | `25D500CE` | `25D500CE` | **逐字节相同** |
| `PROJECT.md` | `BB099FB4` | `BB099FB4` | **逐字节相同** |

也就是说，实战实例的 👑 区仍写着「[如果用户明确告诉你是 TPM 请把这里替换为你的名字]」，`CHARTER.md` 仍写着 `[Agent1]`、`[YYYY-MM-DD]`，`PROJECT.md` 仍是 `[项目名称]`。**一个「用自己管理自己」的样板，其最高规则文件从未启用。** 同时缺 `dashboard.md`（TPM 每日维护的人类视图）、`REGISTER.md`（入职登记）、`review-guide.md`。

### 3.2 端到端闭合链 = 0 条

| 环节 | 实测 |
|---|---|
| TASK | 33 |
| REPORT（按编号展开合并报告） | 21 |
| **REVIEW_REPORT** | **1**（`REVIEW_REPORT_036`，而对应的 `TASK_036` 文件不存在） |
| ✅ ACCEPT 结论 | 0 |
| 已读标识 `> ✅ 已读 BY` | 0 / 32 |
| REVISION 文件 | 0 |

**TASK → REPORT → REVIEW_REPORT → ACCEPT → 归档，完整走通的链路：0 条。**

审查覆盖率尤其刺眼：33 个 TASK 中 **30 个标了 P1/P2**，但全实例只有 **1 份** REVIEW_REPORT → **双重审查覆盖率 ≈ 3%**。而 `README.md` §1.4 把它写成硬性规则：「任何代码经另一位 AI 审查后才能合并」。

### 3.3 旗舰机制的两个样板文件是空模板

`REPORT_037_R1/R2` 是框架多轮次增量文件链的**唯一对外样板**（`DECISION_024` + `TASK_037` 的全部产出）。实测两文件仍是未填写的模板：`{{author}}`、`{{DATE}}`、`{{task_1}}`、`{{status}}` 占位符原样保留，`【审查摘要】` 整节仍是 HTML 注释，结尾却是 `> ✅ 已归档 2026-06-11`。**协议的自我演示证据等于没有。**

### 3.4 决策层：41% 的决策没有合法落地物

`README.md` §六 规定「最终产物只有 TASK 和 TODO」。25 份 DECISION 的结构化检查结果：

- **11 份**的「最终产物」表里没有 TASK/TODO（写的是 Git tag、commit、"已在 DECISION_004 中体现"、"不需要新建 TASK"…）
- **4 份**缺「替代方案」节（未记录被排除的选项）
- **3 份**缺「最终产物」节

伪 DECISION 三个典型：
- **`DECISION_025`**：状态「⏳ 待定」、`Round 4: 结论待定`、无 `## 决策` 节——**选项未收敛、选择未做出**，正是规范明令「不写 DECISION」的情形，却占了 66 行。
- **`DECISION_008`**：与 `DECISION_004` 的决策正文**逐字相同**，最终产物自陈「已在 DECISION_004 中体现」→ 重复记录、零新产物。
- **`DECISION_011`**：显式声明「不需要新建 TASK」——**但这项被 `DECISION_012` 主动追认并补建了 TASK_013~015**。这是框架**自纠能力真实生效**的最强正面证据。

### 3.5 15 个模板，6 类零使用

`NOTICE` / `REVISION` / `BLOCKING` / `BLOCKING_REPLY` / `TASK_TEST` / `TEST_REPORT` 在实战实例中**实例数为 0**。规范把它们写成流程的一部分，实际从未被走通。

### 3.6 对外数字错了 2.7~3.5 倍

`README.md:172` 与 `README_EN.md:173` 均写「**9 份 DECISION、12 份 TASK、2 份 TODO**」，`CHANGELOG.md:72` 同样。实际是 **25 / 33 / 7**。这段文字的定位是「真实证据」。

---

## 四、英文版：97% 还是中文

### 4.1 全量比对结果

`collaboration_en/` 与 `collaboration/` 的 68 个文件逐一比对：**54 个逐字节相同**。不同的只有 7 个 markdown（`ACTIONS.md`、`CHARTER.md`、`dashboard.md`、`PROJECT.md`、`REGISTER.md`、`TPM.md`、`scripts/README.md`）。

也就是说：**`collaboration_en/README.md`（Agent 操作手册主文件）、全部 15 个模板、全部 26 个脚本，统统还是中文。**

### 4.2 唯一翻译过的 TPM.md 是坏的

`collaboration_en/TPM.md` 的字节头是 `20 3E 20 20 20 F0 20 9F 20 9B 20 91`——`F0 9F 9B 91` 是 🚨 的 UTF-8 三字节，但**每个字符后面都被插入了空格**，且边框字符变成 `�`。这是翻译管道的字符级编码损坏，实测正文为：

```
#   T P M . m d   � � � �   T P M   C o d e   o f   C o n d u c t
```

### 4.3 根因：CI 工作流从未被提交

```bash
git ls-files .github/workflows   # → 0 个文件
```

`.github/workflows/sync-english.yml` **只存在于本地工作区，从未进入 git**，因此这个 CI **一次都没有运行过**。这同时解释了 4.1 和 4.2。

工作流本身即使运行也有缺陷：
- **无 API Key 时仍会提交**：第 107-112 行会创建带 `[TODO: translate]` 标记的提交（把破损英文合进 main）
- **不跑任何测试**：`python -m py_compile` 都没有
- **`translate-en.py` 与工作流职责重叠**：工作流做变更检测，脚本自己也有 `--check`，两套逻辑
- ✅ **一个设计做对了**：`paths:` 过滤不含 `README_EN.md` 与 `collaboration_en/`，因此不会自反馈循环

---

## 五、版本与文档漂移

| 项 | 宣称 | 实际 | 证据 |
|---|---|---|---|
| 运行时版本 | `v3.4.1` | **`v3.3`** | `collaboration/README.md:9`；CHANGELOG 明写「collaboration/README.md 承载运行时版本（v3.4.1）— Agents see this」 |
| 规则章节数 | 12 章（2 处） | **13 章** | `README.md:148,191`；实数 一~十三 |
| `reviews/` 目录 | 仍列在 3 处 | **v3.4.0 已删除** | `README.md:42,199,213`；`.gitignore` 仍忽略它；`CHARTER.md` 模板 §1.1/§3.2 仍声明该目录 |
| 实战实例规模 | 9 DECISION / 12 TASK / 2 TODO | **25 / 33 / 7** | `README.md:172` |
| 模板数 | 15 | 15 ✓ | — |

**工作区当前处于一次重构中途**：`README_CN.md` 已删除、`README.md` 改为中文主入口、`README_EN.md` 与整个 `.github/workflows/` 与 `translate-en.py` 全部未提交（6 项未提交改动）。此时 `collaboration_en/` 与 `README_EN.md` 的对应关系处于**半迁移态**。

---

## 六、仓库卫生

- **零测试**：全仓无 `pytest`/`unittest`/`conftest.py`/`pyproject.toml`/`requirements*.txt`；CI 也不跑任何脚本测试 → 上述 P0 **没有任何自动化拦截**
- **Python 版本未声明**：6 个文件使用 PEP 604（`X | None`）且无 `from __future__ import annotations` → 实际最低 3.10，而 `AGENTS.md` 只写「Python 3」
- **文档谎报依赖**：`translate-en.py:19` 声称需要 `pip install requests`，实际用标准库 `urllib`
- **本地残留**：`collaboration/inbox/TASK_001_GENERATED_TPM@TPM.md`、`TASK_002_GENERATED_TPM@TPM.md` 是脚本自测残留（内容为「# 测试 / 测试任务」「自动化测试」），未被 git 跟踪（`.gitignore` 已忽略），属本地噪声
- **`reasonix.toml` 已被 gitignore ✓**，但内含另一个项目的绝对路径与超长 allow 规则 → 属本地配置，注意勿外传
- **`practices/wolf-judge/examples_en/` 确实翻译了 ✓**（11 个文件全部 differing）——这是全仓唯一维护到位的双语副本

---

## 七、历史建议落地对照表

`docs/management-plan-20260609.md` 提出的 8 项 TASK，到今天的实际状态：

| # | 建议 | 状态 | 证据 |
|---|---|---|---|
| 001 | 英语版本去中心化 | ❌ **未落地** | workflow 未提交、EN 未翻译 |
| 002 | 模板验证器 | ✅ **已落地** | `scripts/lib/validate.py`（v3.4.0 合并入 scripts） |
| 003 | CHANGELOG 自动化 | 🟡 **半落地** | `extras/changelog-automation/generate.py` 存在，但 CI 不调用 |
| 004 | 征集 3 个新实践案例 | ❌ **未落地** | `practices/` 仅 1 个（wolf-judge） |
| 005 | 社区贡献规范 | ✅ **已落地** | `CONTRIBUTING.md` + 协议感知 PR/Issue 模板 |
| 006 | 框架自升级闭环 | 🟡 **规范已落地** | `README.md` §十三 在位，未端到端验证 |
| 007 | 分层协议 Layer 1/2/3 | ❌ **未落地** | 全仓 grep 0 命中 |
| 008 | 模板注册表 | ❌ **未落地** | `PROJECT.md` grep 0 命中 |

**8 项中：完成 2、半成 2、未动 4。** 未动的 4 项里有 3 项（001/004/007）直接对应本次发现的 P0 区域。

---

## 八、问题清单（按优先级）

### P0 — 会让「合规」变成假象

| # | 问题 | 证据 | 建议修法 |
|---|---|---|---|
| P0-1 | `validate_all` 返回 list，调用方按 dict 消费 → 汇总恒为 0，恒报「✅ 完成」 | `lib/validate.py:199-225` vs `_common.py:635-639`、`validate-all.py:58-62` | 让 `validate_all` 返回带 `summary` 的 dict（或调用方按 list 自行汇总） |
| P0-2 | `validate-all.py` / `validate-file.py` 传 `str` 必崩 | 实测两次 `AttributeError` | 传 `Path(d)` / `Path(filepath)` |
| P0-3 | `ACTIONS.md` 解析写死中文表头 → 英文版脚本层全废 | `lib/actions.py:110,115,118` vs `collaboration_en/ACTIONS.md` | 表头关键词表按语言双份，或改用列序解析 |
| P0-4 | 中文主副本 `ACTIONS.md` 链路表为空 → 主副本创建态不可用 | `collaboration/ACTIONS.md:33-35` | 空表即报错；或以 `REGISTER.md` 为名册来源 |
| P0-5 | `AGENTS.md` 推荐入口不可用（根目录 import 失败 / GBK 崩溃 / 位置参数被吞） | 实测 3 处 | `charterTool` 内部 `stdout.reconfigure(encoding="utf-8")`；改文档为 `print(json.dumps(..., ensure_ascii=False))` 与 `--body/--ref` 形式 |
| P0-6 | 命名正则拒绝连字符标识 → 实例 55/98 文件不合规，且「不认识 = 内容免检」 | `lib/naming.py:19` vs `lib/validate.py:255-257` | 正则放宽为 `[A-Z]+(-[A-Z]+)*`；UNKNOWN 也应跑内容校验并单独报告 |
| P0-7 | 英文版 97% 仍是中文；CI 工作流从未提交 | `git ls-files .github/workflows` = 0 | 提交 workflow 并真跑一次；或诚实降级宣称 |
| P0-8 | 实战实例的体制文件是未启用模板 | 4 个核心文件 MD5 与空白模板相同 | 补签 👑、填 CHARTER/PROJECT、补 dashboard/REGISTER |

### P1 — 让规则实际落不了地

| # | 问题 | 证据 | 建议修法 |
|---|---|---|---|
| P1-1 | 双重审查覆盖率 3%（30 个 P1/P2 TASK，只有 1 份 REVIEW_REPORT） | 全实例统计 | TASK 模板加 `审查级别` + `reviewer` 必填字段（**现在模板本身就没有这个字段**——规则层缺字段是根因） |
| P1-2 | 端到端闭合链 0 条；已读标识 0/32 | 全实例统计 | 把「ACCEPT 计数 / 已读标识」纳入 `daily-check.py` 巡检项 |
| P1-3 | `REPORT_037_R1/R2` 是未填写模板 | 占位符原样保留 | 用真实内容重写；脚本层加「模板占位符残留」检测 |
| P1-4 | 41% 的 DECISION 无合法落地物；4 份伪 DECISION | 25 份结构化检查 | DECISION 模板加「落地物」必填校验；DECISION_025 降级为讨论附件；合并 DECISION_008/004 |
| P1-5 | TODO 生成器产出与自身正则冲突 | `lib/naming.py:178` vs `:29` | 统一为两段 |
| P1-6 | 大小写、日期不校验 | `re.IGNORECASE`、`\d{8}` | 去 IGNORECASE 或加 `strptime` 校验 |
| P1-7 | REPORT 交叉引用搜错目录；`REPORT_R1` 巡检不可见 | `lib/validate.py:85-98`、`lib/patrol.py:114` | 改目录；正则加 `(_R\d+)?` |
| P1-8 | 归档判定写死中文 `"> ✅ 已读 BY"` | `_common.py:685` | 抽常量 + 支持英文标记 |
| P1-9 | 版本号回填（v3.3 → v3.4.1）、章节数（12→13）、`reviews/` 残留、实战实例数字 | §五 对照表 | 一次性修完，别留待下个 Agent 发现 |
| P1-10 | 子进程输出用 locale 解码，与子进程强制 UTF-8 冲突 | `agent.py:83`、`tpm.py:76` | 显式 `encoding="utf-8", errors="replace"` |

### P2 — 健壮性与一致性

- 命令转发无白名单，`agent.py NAME ../../x.py` 可执行任意脚本（`agent.py:140`、`tpm.py:109`）
- 多处静默吞错：`agent.py:110-111`、`lib/patrol.py:62-63`、`daily-check.py:59-60,120-121`
- `naming` 与 `lib.naming` 双模块身份（`_common.py:17` vs `lib/validate.py:30`）——当前无状态不致错，但脆弱
- 归档标记用 ISO 日期、文件名用 `%Y%m%d`——两套日期格式并存
- `translate-en.py` docstring 谎称依赖 `requests`
- 最低 Python 版本未声明（实际 ≥3.10）
- `collaboration-live/` 不在 CI 同步范围，只能人手同步（`git log 13faa74` 即手写同步提交）
- `tpm.py:103` 把 `new-review-report.py` 提示成 `REVIEW-REPORT.PY`

---

## 九、建议路线

**Phase 1 · 止血（1 周）** — 让「自检」真的能自检
1. 修 P0-1 / P0-2（`validate_all` 契约 + 传 `Path`）——两个小改动，直接消灭假通过与崩溃
2. 修 P0-5（`charterTool` 加 UTF-8 reconfigure + 改 `AGENTS.md` 入口写法）
3. CI 加两条最小防护：`python -m compileall collaboration/scripts` + 一个 smoke test（断言 `charterTool('TPM')` 返回非空且不抛异常）
4. **把「审查覆盖率」做成 `daily-check.py` 的一个指标**——当前 3%，让它每天可见。这是把信任哲学从口号变成可度量的东西，成本最低、说服力最高

**Phase 2 · 还债（2 周）** — 让规范与事实对齐
5. 命名正则放宽 `[A-Z]+(-[A-Z]+)*`（一行），统一日志名与 `NNN` 字母后缀；同步修 `RULES_CATALOG.md`
6. 补 `collaboration/ACTIONS.md` 链路表 + 「空表即报错」守卫；`lib/actions.py` 表头关键词双语化
7. 一次性清版本漂移：版本号、章节数、`reviews/` 残留、实战实例数字
8. `TASK` 模板补 `审查级别` + `reviewer` 必填字段——**这是 P1-1 的根因，也是全套规则里最划算的一个字段**

**Phase 3 · 兑现承诺（1~2 月）** — 决定英文版与实战实例的去向
9. 二选一，不要含糊：
   - **兑现**：提交 CI workflow 并跑通，`templates/` 改为真翻译（当前 `translate-en.py:57` 设为 `copy-dir` 是「按设计」，但与 `lib/validate.py:55-71` 的英文表头表直接矛盾——必须裁一个）
   - **诚实降级**：明说「英文版仅覆盖核心 7 个文件」，把 `collaboration_en/` 定位为 partial
10. 实战实例补齐 `dashboard.md` / `REGISTER.md`，签掉 👑 区，填完 CHARTER/PROJECT
11. 把 `REPORT_037_R1/R2` 用真实内容重写，并补一条**完整走通的** TASK→REPORT→REVIEW_REPORT→ACCEPT 链——**一条就够**，它比 33 个半成品更有说服力
12. 决定 `collaboration-live/` 的定位：是「最小演示」还是「合规样板」。如果是后者，它的合规率必须先追上来

**Phase 4 · 可选** — 把「规模未验证」补上：招 1~2 个真实外部实践案例（`practices/` 目前只有 1 个自有案例，且 `examples_en/` 是全仓唯一维护到位的双语副本）。

---

## 十、方法与局限

**已执行的验证**：全量通读协议层（13 章 + TPM.md + 宪章 + 15 模板）；实跑脚本层（统一入口三态、两个 CLI、命名往返测试、`daily-check.py`）；用框架自带工具校验框架自己的实战实例；三份框架副本逐文件哈希比对；git 历史与 tag 追溯；三路并行子审计交叉验证。

**未验证 / 存疑**：
- 未运行 `translate-en.py`（需 `LLM_API_KEY` 且会写 `collaboration_en/`），翻译管道端到端未验证
- 未执行创建态与归档命令的**写入**路径（会产生持久副作用），相关结论为代码路径推断
- 子进程 GBK 解码崩溃、`patrol.py` 漏掉 `REPORT_R1` 为代码级推断，未在 cp936 控制台复现
- 实战实例最新文件为 2026-06-13，此后若有新文件不在本次范围
- `TRI-PAIR` 实体性质不明（文件名与正文互斥，无入职记录与日志）
- 本次分析全程只读：未修改任何项目文件、未执行 git 写操作；临时分析脚本已清理
