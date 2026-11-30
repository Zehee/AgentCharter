# AgentCharter 迭代账本（Iteration Ledger）

> 目标：以架构师 + 各角色视角审查缺口、清理冗余设计，使项目高可用、自洽、低开销、易成为 high-star 项目。
> 方法：每轮「验证 → 修复 → 复验」。审计基线 `docs/deep-analysis-20261026.md`（只读审计，结论已逐项复核）。
> 🏁 **里程碑（R66）**：审计基线 §2-§9 全部问题处置完毕（修复 / 设计裁决 / 有据跳过 / 转待用户决策），详见各轮记录。
> 约束：**不执行 git commit**（等用户明确要求）；所有修改先落在规范副本 `collaboration/`，再同步 `collaboration_en/`、`collaboration-live/`。

## 阶段总结（每阶段详情见轮次日志）

| 阶段 | 轮次 | 主题 | 关键产出 |
|------|------|------|---------|
| 一 | R1-R8 | 审计与止血 | 执行层 P0 全修复（假通过校验器/CLI 崩溃/命名正则/双语解析）、live 样板兑现、全仓第一条端到端闭合链 TASK_040、治理指标、文档一致性清零 |
| 二 | R9-R14 | 深化与门禁 | CONTRIBUTING/PR/REGISTER 对齐、4 类文件创建 bug（自增编号）、tests 回归集 + CI 门禁、EN 核心文档全翻译、README star 转化 |
| 三 | R15-R18 | 收敛与证据 | 全仓路径 sweep、红线文字修正、events 幽灵目录裁决、v3.4.2 定版、审计报告处置注记 |
| 四 | R19-R25 | 规范同步 | 中英 REGISTER reviews/ 残留修复、白名单回归（new-todo）、TASK_TEST wrapper、嵌套残留清除 + 同步守卫补强、全链验证轮 |
| 五 | R26-R49 | 自洽闭环 | 导入双轨归零、双语表头校验、快照数字守卫、审计 P2 终审、007 分层协议轻量落地、迭代自身文件化（PROACTIVE_REPORT_008）、CHANGELOG 3.4.2 并入全部产出 |
| 六 | R50-R85 | 证据固化 | 五阶段总结节、三副本守卫扩展（scripts/templates/live README）、解析器健壮性、审计全章节收口（§4/§6/§9）、004 预热（TEMPLATE）、008 注册表、枚举扩展、独立 CI 门禁 |
| 七 | R86-R100 | 对齐与收尾 | EN 结构对齐守卫（缺整节修复）、测试 31 用例口径统一、commit 计划细化（6 批）、临时物清理、终检轮 |

## 轮次日志

| 轮 | 内容 | 状态 |
|----|------|------|
| R1 | 审计基线：复核 deep-analysis 全部 P0（validate-all 崩溃、validate_all list/dict 契约错配、DECISION 正则拒绝连字符、ACTIONS 解析写死中文、AGENTS.md 入口失效），全部属实；通读 9 个脚本 + 中英 ACTIONS 表头结构 | ✅ |
| R2 | 脚本层 P0 批次：validate 契约修复、Path 修复、命名正则放宽（连字符标识/REVIEW_TASK 可选 DESC）、TODO 生成器补 SOURCE 段、validate_name 加大写+日期校验、UNKNOWN 免检修复、patrol 多轮次可见、REPORT 交叉引用目录修正、ACTIONS 双语解析+键名归一、归档已读标记双语、charterTool UTF-8、CLI 白名单+编码修复+hint 拼写、TODO 自增编号 | ✅ |
| R2b | 沙箱端到端 smoke（TASK/REPORT/TODO 创建 + JSON 拒绝 + 巡检 + validate-all + archive skip）全通过；新增 new-todo.py；中文标题 DESC 回退质量修复（UNNAMED + desc_warning）；修复自引入 bug（.md 小写后缀误伤大写检查）；三副本同步；live 实例实测：8 DECISION 中 4 过 4 不过，暴露真实数据缺陷（TASK_030/031/032、REPORT_042 引用缺失） | ✅ |
| R3 | daily-check 治理指标：审查覆盖率（live=0.05）、ACCEPT 数（=0）、已读标识比例——「双重审查」从口号变数字 | ✅ |
| R4 | 文档一致性：版本号 v3.3→v3.4.1（中英 collab README）、章节数 12→13、reviews/ 残留全部清零（README 中英×3、AGENTS.md、.gitignore、CHARTER 中英×2）、live 数据 25/33/7、scripts/README README_CN→README + new-todo 命令、AGENTS.md Commands 重写为可执行命令 + Architecture 表更新、CHANGELOG 结构修复（Unreleased 归位/记录本轮修复/link 定义/3.3.0 重复段合并）、gitignore 补 collaboration_en 运行时目录 | ✅ |
| R5 | live 数据缺陷勘误（DECISION_018 落地批注 / REPORT_037_R1R2 空模板批注）+ 样板兑现：CHARTER v1.1、PROJECT、👑=TPM-PAIR、dashboard、REGISTER。**端到端链 TASK_040→REPORT_040→REVIEW_REPORT_040(ACCEPT)→已读→全链归档走通**（全程真实脚本；期间发现并修复 REVIEW_REPORT「范式相关」存放位置解析断裂 → charterTool 增 target_dir 覆盖参数）。指标 0.05→0.09，ACCEPT 0→1。validate-all 8/8 全通过 | ✅ |
| R6 | tests/ 回归集 14 用例全绿（naming 往返/契约/双语/沙箱创建态/三副本同步）；CI 门禁改造（compileall+unittest、无 API key 跳过翻译不再提交破损文件）；collaboration_en/TPM.md 编码损坏修复（回填中文源）；Python≥3.10 声明；translate-en 依赖说明纠正；归档日期格式统一 %Y%m%d | ✅ |
| R7 | 冗余收敛：三副本一致性回归测试（防修一漏二）；docs/README.md 元文档索引（活跃/历史快照分层）；DECISION_008（重复）/DECISION_025（伪决策）/RULES_CATALOG（v3.3 快照）勘误批注；extras/changelog-automation 保留并在索引中定位 | ✅ |
| R8 | README star 转化（中英）：badges 行、「何时不用」诚实边界节、结尾 Star/贡献入口、collaboration_en 部分翻译诚实声明；角色走查（TPM/External/新人/Sub-Agent）主要缺口已由 R2-R7 覆盖 | ✅ |
| R9 | 核查批次：CONTRIBUTING 结构树更新（13 章/去 reviews/补 6 目录）；PR 模板加「三副本同步+测试」检查项；REGISTER 决策记录行澄清（非协作通道）；wolf-judge 120+ 数字核实自洽；删除 agent.py 死代码 `_auto_proactive_report`（new-decision.py 自身已实现 body 模式版）；**修复 4 类文件创建不可用的产品 bug**（PROACTIVE_REPORT/NOTICE/REPLY/BLOCKING 缺自增编号注册）；新增全类型创建矩阵测试（14 种可创建类型逐一落盘验证） | ✅ |
| R10 | CHARTER 红线文字修正（`{TYPE}_{NNN}_{DATE}_{author}@{recipient}` 对无 recipient 类型不成立 → 段间/段内/双后缀描述，3 处模板/实例+英文版）；AGENTS.md Notes 固化回归基线与端到端链笔记；live logs 核查（tpm-log/kimi-log 齐备）；TODO 模板 DESC/SOURCE 指引核查（已齐备） | ✅ |
| R11 | 全仓证据核验：live 实例数字再核（TASK 34）并更新 README 中英；文档引用路径全量 sweep（ALL PATHS EXIST）；AGENTS Commands 加「链路表需先登记」前提注 | ✅ |
| R12 | 范式兼容核查：review-guide 范式一（TPM 直接审查）中 REVISION 引 REPORT 而非 REVIEW_REPORT，REF_MAP 补 REPORT 兼容（原配置会误拒范式一路径）；矩阵测试补范式一显式覆盖（16 用例全绿） | ✅ |
| R13 | **collaboration_en/README.md 全量手动翻译**（13 章英文版，含 v3.4.1 语义修正：连字符标识/无 recipient 类型/双范式位置）——国际用户入门路径打通 | ✅ |
| R14 | **collaboration_en/TPM.md 全量手动翻译**（10 节英文版）。EN 核心双文件（README+TPM）完成；其余 EN 文件留 CI（需 key）或后续轮次 | ✅ |
| R15 | collaboration_en/review-guide.md 全量翻译（三范式）；EN 核心文件健康检查（9 文件无编码损坏——ACTIONS/CHARTER/PROJECT/REGISTER/dashboard 此前已由翻译管线覆盖） | ✅ |
| R16 | **双语表头校验修复**：validate_content 按路径判语言导致英文实例对中文模板输出全误报 → 改为 CN/EN 同义字段任一命中即通过；测试补双语兼容用例（17 用例全绿） | ✅ |
| R17 | **发布准备 v3.4.2**：CHANGELOG [Unreleased] 定版为 [3.4.2]（17 项 Fixed + 6 项 Added + 4 项 Changed，含 R9-R16 全部产出）；collaboration/README 版本号中英 bump；link 定义补全 | ✅ |
| R18 | 审计报告处置状态注记（deep-analysis 头部：P0/P1 已修复、证据层已兑现、遗留项明示）；live 实例框架副本同步（README 版本行、TPM.md 对齐框架） | ✅ |
| R19 | EN 核心文件核查补全：EN CHARTER 双 §8 编号修复；**EN REGISTER + CN REGISTER 共 4 处 `reviews/` 残留修复**（R4 的 grep 过滤词漏网——精确 sweep 清零）；EN REGISTER 决策行加注；PROJECT/REGISTER/CHARTER 确认为完整英文（翻译管线此前已覆盖） | ✅ |
| R20 | extras/changelog-automation 实测（可用，关键词分类需人工整理）→ docs/README.md 索引描述更新；wolf-judge README_en 与 examples_en 核对一致（120+ 引用、11 文件） | ✅ |
| R21 | **框架规范同步缺口修复**：live ACTIONS.md 移除已废除的 `decisions/DECISION` 通道行（对齐框架 ba11e4e）+ 加非通道说明注；live logs/tpm-log.md 补记 2026-11-20 迭代日志（dogfooding 合规） | ✅ |
| R22 | templates/ 双语索引（collaboration/templates/README.md：15 模板×写者/位置/用途，中英对照）；docs/README.md 工具描述按实测更新 | ✅ |
| R23 | **白名单回归 bug 修复**：new-todo.py 未加入 tpm.py COMMANDS（R2 收紧白名单时遗漏，`tpm.py TPM new-todo` 被拒）→ 修复 + 白名单完整性测试（2 用例）；**TASK_TEST CLI wrapper 缺失** → 新增 new-task-test.py；hint 下划线文件名修正（4 处）；scripts/README 命令表补全 | ✅ |
| R24 | live 实例框架文件同步纪律：README 同步 v3.4.2 + 重新签名（👑=TPM-PAIR 保留）；review-guide.md 补入 live（CHARTER §3.1 引用此前悬空） | ✅ |
| R25 | 全链回归验证轮：tests 全绿 + 三副本 compileall + 三实例 validate-all exit 0 + live 治理指标正常 | ✅ |
| R26 | **导入双轨收敛**：lib/validate.py `from lib.naming` → 平铺 `from naming`（与其他 lib 模块一致）；_common.py 全部局部导入（patrol/actions）收敛到顶部（消除 sys.path hack 双身份隐患）；patrol/tpm/agent 巡检路径实测通过 | ✅ |
| R27 | 版本引用一致性：live PROJECT/dashboard 的 v3.4.1 → v3.4.2、"待发布" → 已定版表述 | ✅ |
| R28 | **迭代自身文件化（dogfooding 闭环）**：live outbox 提交 PROACTIVE_REPORT_008（R1-R27 总结 + v3.4.2 分 6 批 commit 建议 + CI key 请求），进入「阅后即焚」流程等用户批注 | ✅ |
| R29 | **幽灵目录清理**：删除空 `collaboration/docs/`（无任何内容与引用）；translate-en.py 移除不存在的源目录映射（三副本）；**PR/Issue 模板双语化**（变更类型/检查清单/Issue 各节中英对照）；账本待办池勾选归档（日期格式统一/EN 已读标记约定/DESC 回退等 4 项闭环） | ✅ |
| R30 | **DECISION 模板「最终产物」强制引导**（审计 P1-4 根因修复）：模板把"后续行动"升级为"最终产物"节，强制落到 TASK/TODO 编号或显式说明理由、禁止留空；三副本同步 | ✅ |
| R31 | dashboard 治理指标节加数字口径注（以 daily-check metrics 为准，README 实例规模同口径）——防硬编码数字漂移 | ✅ |
| R32 | 测试覆盖补缺：redlines 双语解析 3 用例（CN/EN 章节/缺文件）+ `_has_read_marker` 双语判定 1 用例（测试总量 21） | ✅ |
| R33 | **events 幽灵设计裁决**：archive/events 无定义/无写入者/从未使用 → 三份 README 6 处引用移除（归档目标改为实际支持的 todos），幽灵目录删除 | ✅ |
| R34 | 全仓引用路径第二轮 sweep：活动文档 ALL PATHS EXIST（CHANGELOG 4 处为历史变更记录中对已删路径的合法描述，非断链） | ✅ |
| R35 | **15 模板英文用途行**（🌐 Purpose(EN)，47 文件 = 3 副本 × 15 + 索引）：EN 用户无需读中文即可选对模板；templates 索引同步三副本；CONTRIBUTING 提交指南补测试门禁提示 | ✅ |
| R36 | **三副本嵌套残留清除**（scripts/scripts/ ×2，cp 语义陷阱产物）+ 同步守卫补强：多余文件检测断言（此前只查缺失不查多余）；`from lib.` 包式导入确认全仓归零；CONTRIBUTING 测试门禁提示 | ✅ |
| R37 | **修复自家审查遗留 🟡**：daily-check `read_markers` 只统计首个目录（break 提前退出）→ 跨 inbox+outbox 计数（live 实测 0/0 → 0/1，正确计入待批注的 PROACTIVE_REPORT_008） | ✅ |
| R38 | CHANGELOG 3.4.2 并入 R29-R37 产出（Fixed +6、Added 扩充、Changed 补双语模板条目） | ✅ |
| R39 | 外层 README 全文通读校对（中英）：结构树补 scripts/ 与 review-guide.md 两行（中英 4 处）；其余连贯性检查通过（:90 与 :179 的「亲眼看看」为引注+完整节，可接受） | ✅ |
| R40 | **live 链路一致性修复**：REGISTER 发起方标识 TPM-PAIR → TPM（对齐 ACTIONS/脚本校验身份，身份表保留结对署名）；ACTIONS 补「自循环审查 KIMI→KIMI inbox/REVIEW_REPORT」行（TASK_040 实际范式此前缺登记）；「审查工具」更名「委派审查」、「审查代码」更名「审查返工」（语义对齐通道）。审计 §七 现状记录于本账本：001 英文去中心化=部分完成（R13-R16 手动翻译核心 3 文件+CI 防呆）、004 征集实践案例=未落地（仅 wolf-judge）、007 分层协议=未落地——004/007 保持开放待社区 | ✅ |
| R41 | EN README 关键段落对照抽查（快速开始/对比表/证据数字/多语言节）——对齐良好，无新缺口 | ✅ |
| R42 | **审计 P2 清单终审**：静默吞错（3 处为合理 fallback 设计，_auto_proactive_report 已删）、双日期格式（R20 统一）、双模块身份（R26 归零）、collaboration-live CI 同步（守卫测试已闭环）、REVIEW-REPORT.PY 拼写（R2 修）——P2 全部处置或有据跳过。**high-star 建议**：仓库 topics 建议配置 `multi-agent` `ai-agents` `file-based` `governance` `agent-orchestration` `llm` `claude` `cursor`（Settings → Topics，需用户操作） | ✅ |
| R43 | KIMI 执行者日志补记（2026-11-20 迭代操作，dogfooding 合规——执行者也须留痕） | ✅ |
| R44 | README 实例规模数字加时间限定「截至 2026-11 / as of 2026-11」（中英）——快照数字不再冒充实时 | ✅ |
| R45 | **审计建议 007 分层协议轻量落地**：collaboration README（中英）头部加 L1核心/L2范式/L3基础设施 分层导读——新 Agent 时间紧只读必读层；007 从「未落地」转「部分落地」 | ✅ |
| R46 | 分层导读同步进 live README（框架文件纪律：cp + 重新签名） | ✅ |
| R47 | **待办池最后 open 项闭环**：README 快照数字与 live 实测一致性守卫并入回归测试（TestReadmeSnapshot，22 用例）——数字漂移时 CI 拦截提醒更新中英 README | ✅ |
| R48 | **端到端自证**：修复后的 validate-file 对待批注的 PROACTIVE_REPORT_008 全绿（类型/命名/内容头/引用，exit 0） | ✅ |
| R49 | CHANGELOG 3.4.2 结构完整性校验（节/子节/条目/link 定义） | ✅ |
| R50 | 账本半程整理：新增五阶段总结节（读者不翻表格即可 grasp 全程） | ✅ |
| R51 | **审计建议 004 预热落地**：practices/README.md 增加质量 checklist（规模数据/完整文件链/定制与否决记录/脱敏样例）+ 索引占位行；新建 practices/TEMPLATE.md 贡献骨架（含「被否决的实验」最有价值节）——社区提交门槛从「模仿 wolf-judge」降到「填模板」 | ✅ |
| R52 | scripts/README 补 charterTool `target_dir` 参数文档（范式相关类型 R5 新增能力此前未写进文档，三副本同步） | ✅ |
| R53 | ACTIONS 模板（中英）空链路表加填表格式指引——**HTML 注释表格方案被解析器误读（3 假身份进 agents 集），实测后改为行首非竖线的引导文字形式**，解析回归 0 行、links_empty 恢复 True；R53 的教训入审计视角：示例文本永远不要用会被机械解析的语法 | ✅ |
| R54 | R53 教训制度化：解析器健壮性回归测试 ×2（HTML 注释表格/引导文字均不得污染链路解析，24 用例） | ✅ |
| R55 | live PROJECT.md 构建命令表补回归测试行（此前漏列最重要的质量门禁） | ✅ |
| R56 | **独立 CI 质量门禁**：新增 .github/workflows/quality.yml（push/PR 全触发，三副本 compileall + 22 回归测试）——此前 compileall+tests 只随翻译工作流的 paths 触发，脚本/测试自身修改无门禁 | ✅ |
| R57 | README 结构树（中英）补 quality.yml | ✅ |
| R58 | dashboard 迭代表刷新为六阶段视图（R1-R57 全覆盖）+ 测试基线数字注 | ✅ |
| R59 | CHANGELOG 3.4.2 补 quality.yml 条目 + 测试数 17→24 口径更新；live README 再同步（R57 结构树改动在 R46 同步之后） | ✅ |
| R60 | 三点核查：REGISTER 自循环行名对齐 ACTIONS（R40 改名残留）；CONTRIBUTING 补 practices/TEMPLATE.md 引用；docs 索引确认无需改 | ✅ |
| R61 | **审计建议 008「模板注册表」轻量落地**：live PROJECT.md 增加「模板注册表」节（全部配置可用 / 实例高频 / 已配置未使用三层，零使用明确不视为缺陷） | ✅ |
| R62 | AGENTS Commands 全条目实测收官：translate-en.py --check 无 key 可跑（exit 0）；EN 核心文件手动同步状态确认 | ✅ |
| R63 | git 跟踪范围验证：live 证据文件（TASK_040 链归档 ×3、PROACTIVE_REPORT_008、日志、勘误）全部被跟踪待提交，符合「live 开放样板」定位 | ✅ |
| R64 | 第 3 次全链回归终检（tests/compileall×3/validate-all×3） | ✅ |
| R65 | **commit 计划细化**：147 处改动盘点完毕，6 批分组落定（见下方「Commit 分批计划」节） | ✅ |
| R66 | **审计 §4 CI 章节终审**：①无 key 仍提交破损翻译→R6 已修；②不跑测试→R6/R56 双 workflow 已修；③职责重叠（工作流 diff 检测 vs 脚本 --check）→**裁决保留双入口**：--check 是本地 dry-run 预览，工作流检测是 CI 自动化，用途不同非冗余 | ✅ |
| R67 | **模板嵌套注释渲染 bug 修复**（R35 自引入）：首行为 `<!--` 的 4 类模板 purpose 行被插进注释块内 → HTML 注释不嵌套，原中文说明会变成可见正文；12 文件修复（purpose 移至注释块后独立成行），抽查确认每文件恰好 1 处 purpose | ✅ |
| R68 | 账本里程碑标注（R66 审计处置完毕）+ docs/README.md 索引状态微调（审计基线"已处置"） | ✅ |
| R69 | **同步守卫扩展到 templates**（此前只查 scripts——R67 的模板修复差点漏同步）：模板三副本一致性测试（16 文件，25 用例总量） | ✅ |
| R70 | **extras/changelog-automation 分类精度修复**：首词精确匹配（ACCEPT→Fixed、fixup→Fixed、sync/task/archive→Changed/Added 等 12 个本项目前缀），替代全文关键词误判（"ACCEPT ... removed" 曾归 Removed）；实测验证 | ✅ |
| R71 | 测试稳定性验证：25 用例连续 3 次全跑均 OK（无 flaky，CI 门禁可靠性确认） | ✅ |
| R72 | collaboration README（中英）§12 统一入口行补 target_dir 提示（与 scripts/README 对齐） | ✅ |
| R73 | **live README 同步守卫**（根因解法——框架每改一次 live 就滞后一次）：差异仅允许 👑 签名行 + live TPM.md 逐字一致测试（27 用例）；守卫上线即抓到 R72 滞后并同步 | ✅ |
| R74/R75 | REPORT_040 审查遗留闭环确认（🟡 read_markers→R37 修、💡 DESC 用法→模板指引+desc_warning）；dashboard「已知风险」节刷新（3 条风险全部演变，新增第 4 条待提交风险） | ✅ |
| R76 | **审计 §9 Phase 3 裁定收官**：条款 10（live 定位=合规样板方向，体制文件已填）✅；条款 11（一条完整链=TASK_040；R1/R2 空模板以勘误批注诚实处置而非造数据重写）✅；条款 12（最小演示 vs 合规样板）→ 已选合规样板并落地。Phase 3 全条款闭环 | ✅ |
| R77 | **审计 §9 全景收官**：Phase 4（征集外部案例）→ TEMPLATE+checklist 预热完成，实际案例征集需社区时间，保持开放。**迭代模式立场澄清**：本轮 77 轮是「用户（仓库所有者）直接指挥执行者」的快速迭代模式，不经 TPM 中转层——框架的 TASK 流程示范于 TASK_040 链与 live 实例的日常运作；不为已完成的真实工作事后补造 TASK 文件（那才是造假） | ✅ |
| R78 | **审计 §6 仓库卫生条目终审**（8 条全收口）：零测试→tests 27 用例 ✅；Python 版本→README/AGENTS/scripts README 声明 3.10+ ✅；translate-en 谎报依赖→R20 修 ✅；本地测试残留→R2 删 ✅；reasonix.toml→gitignore 已覆盖 ✅；examples_en 双语→templates 同步后不再是唯一 ✅；最小 Python 版本（PEP 604）→随 3.10+ 声明 ✅；docs/archive 陈旧引用→R33 幽灵目录清理时消除 ✅ | ✅ |
| R79 | 快速开始补 git clone 入口（中英）——新人第一步是 clone 而非 cp，降低入门摩擦 | ✅ |
| R80 | 双副本 ACTIONS 解析终验：CN/EN 空链路表均解析 0 行（R53 引导文字形式在两种语言下均不污染解析） | ✅ |
| R81 | **EN↔CN 结构同步核查**：7 个核心文件 h2 标题数全一致（README 15/15、TPM 17/17、CHARTER 9/9 等）——手动翻译版与中文源无结构性漂移 | ✅ |
| R82 | dashboard 快照复核（脚本化 5 项检查）——抓到 dashboard 缺 TASK 总数行，补齐后 5/5 OK；实测口径 DECISION 25 / TASK 34 / TODO 7 / 覆盖率 0.09 / ACCEPT 1 全一致 | ✅ |
| R83 | 端到端示范链三文件校验器终验：TASK_040 / REPORT_040 / REVIEW_REPORT_040（归档后）全部 name_valid + 内容头齐 + 引用全解析，exit 0 ×3 | ✅ |
| R84 | **归档逻辑测试守卫补齐**（archive.py 移动+改内容高风险操作）：DIR_MAP↔FALLBACK_FLOWS 同源检查（LOG_ENTRY 例外有据：日志只追加）+ archive_single 移动/标记断言；测试过程抓到并修正 2 个测试自身问题（文件名连字符、单行 def 语法） | ✅ |
| R85 | 测试数口径统一（CHANGELOG/dashboard/PROJECT → 29）；CHANGELOG 回归套件条目补 templates/live-README/archive 守卫描述 | ✅ |
| R86 | **日志操作枚举不完备修复**（规范跟随现实）：live 日志 12 处枚举外分类审计 → 框架枚举扩展 +Archive/+Annotate/+Execute/+Plan（真实高频操作），中英同步 + live README 守卫再次拦截滞后并同步；历史日志条目保留原貌不改（append-only） | ✅ |
| R87 | **EN README 缺整节修复**：`🌐 Multilingual Maintenance` 节在 EN 版完全缺失（CN :250-268 → EN 直接跳 License）——补齐翻译；h2 节数 CN 10 = EN 10 对齐。R81 的结构核查只覆盖 collaboration/ 下 7 文件，外层 README_EN 是本轮才纳入 | ✅ |
| R88 | R81/R87 教训固化：README 章节对齐守卫测试 ×2（节节数对齐 + 多语言节存在性，31 用例） | ✅ |
| R89 | 三项核查：EN CHARTER/PROJECT 内容级翻译质量抽查（良好，R19 修正后结构完整）；practices/TEMPLATE.md 双语化（节标题中英对照 + 中文可填写声明，中文贡献者门槛降低）；dashboard↔ledger 口径联动复核 PASS（R82 五项检查与六阶段表一致） | ✅ |
| R90 | **90 轮里程碑大巡检**：31 tests / compileall ×3 / validate-all ×3 exit 0 / live 治理指标正常 / 工作区 148 处改动待提交（6 批计划就绪） | ✅ |
| R91 | .tmp-smoke 临时验证目录清理 + .gitignore 防护（tmp-smoke/ 防误提交） | ✅ |
| R92 | CHANGELOG 3.4.2 通读校对：补 2 条漏记（R86 枚举扩展 / R89 TEMPLATE 双语化），结构/重复/矛盾检查通过 | ✅ |
| R93 | AGENTS.md Notes 补总状态快照第三条（审计处置完毕/91 轮/v3.4.2 待 commit/31 用例/同步守卫提醒） | ✅ |
| R94 | 账本表格行完整性终检：R53 行内容含裸竖线破坏列数（同坑再现）→ 全角化修复，95 ✅ / 3 ⏳ 行全部 5 列规范 | ✅ |
| R95 | CONTRIBUTING 最终通读校对：通过，无修改（结构树/TEMPLATE 引用/测试门禁提示均就位） | ✅ |
| R96 | live CHARTER 技术基线表补回归测试行 + 治理指标基线刷新（0.05 → 当前 0.09） | ✅ |
| R97 | README 第 2 次全文通读终检：改动密集区（快速开始 clone/实践案例/结构树）连贯性通过 | ✅ |
| R98 | 账本阶段总结节扩至七阶段（R86-R100 对齐与收尾） | ✅ |
| R99 | 第 4 次全链终检：31 tests / compileall ×3 / validate-all ×3 exit 0 / 治理指标正常 / extras 编译通过 | ✅ |
| R100 | **交付状态固化**：100 轮迭代完成。四维度终态——高可用（31 用例回归 + 双 CI 门禁 + 三副本守卫）、自洽（路径全通/身份统一/结构对齐/口径统一）、低开销（死代码/幽灵目录/双轨导入全清）、high-star（badges/诚实边界/双语核心文档/TEMPLATE/topics 建议）。**待用户决策**：① commit（6 批计划）② push ③ LLM_API_KEY ④ topics。审计 §1-§9 处置率 100%（修复/裁决/有据跳过/转决策） | ✅ |
| R101 | 新目标首轮·翻译引擎与巡检误报修复：① `needs_translation` 恒误报（翻译产物与中文源字节必不相等 → CI 每次 push 全量重译 9 文件 + churn 提交、`--check` 永久谎报），改为 `.translation-state.json` 记录「上次成功翻译时的源哈希」，源未变即跳过；② `translate_file` 拒写 `[TODO: translate]` 输出（API 失败不覆盖现有英文文件、不记状态，下次重试——与 CI 防呆同口径）；③ 删除被 copy-dir 掩蔽的 `scripts/README.md` translate 死条目（翻译输出即被复制覆盖，纯浪费 LLM 调用）；④ `--check` copy-dir 升级为逐文件哈希对比（此前只比文件数，内容漂移不可见）；⑤ daily-check 未填充字段误报修复（DECISION_023/024 正文行内代码 `{{变量名}}`/`{{round}}` 是占位符引用而非未填字段，先剥离行内代码再扫描）；⑥ sync-english.yml 提交步骤加 `.translation-state.json`。回归 31→41 用例全绿 | ✅ |
| R102 | EN 镜像 9 文件逐一验证当前性并种子状态：根 README 逐节语义 diff（实践案例 EN 链接目标 README_en.md/examples_en/ 存在性核实）、dashboard.md 全文 diff（mtime 新≠内容漂移）、collab README §12 目标核对（EN §12 = CN §十二，charterTool 行 1:1）、其余 7 核心文件引用 R81/R87/R89 内容级对照 + mtime 佐证（EN 触碰均晚于 CN）。`.translation-state.json` 种子 9 条 → `--check` 报「全部已最新」。CI 配 key 后首跑即跳过已验证文件，仅 CN 变更文件重译；未配 key 时 EN 保持人工当前版 | ✅ |
| R103 | 账本待办池两条 open 项清零：① `_common.py` 导入双身份收敛——`classify`/`validate_all`/`archive_chain` 上提模块顶部，删除 `_archive_chain` 中指错目录的 `sys.path.insert`（往 lib/ 插但 archive.py 在 scripts/ 根，一直靠入口目录侥幸解析）；核实 archive.py 无反向依赖（无循环风险），charterTool validate-all 冒烟通过；② extras/changelog-automation 接入 CI 裁断收口：刻意不接入（CHANGELOG 人工策展原则 + 首词映射只是草稿参考），定位写进 generate.py docstring。待办池现在仅剩用户决策项 | ✅ |
| R104 | 全量审核扫描：① **P1 白名单缺口**——`new-proactive-report.py` 存在但被 `agent.py` COMMANDS 拒绝，外部 Agent 的旗舰主动通道（REGISTER 五大动作之一）CLI 不可达；已加入白名单并实测（命令被接受，空 ACTIONS 返回可操作提示），scripts README 表行同步；② scripts/README.md 补「全部脚本清单（20 个）」表——此前 `new-notice/new-proactive-report/new-reply/new-review-task` 四个脚本全文未提及，TEST_REPORT 创建路径勘正（charterTool + ref=TASK_TEST NNN，非 new-report.py）；③ docs/governance-sharding-20260609.md 加处置说明（`details/` 目录为方案草图未实施，4 个死链接属示意非导航）；④ 核查清零：SECURITY.md 存在（root）、全库相对链接 0 断链、模板索引 15/15、JSON 模式残留 0、.gitignore 口径与 README 部署说明一致 | ✅ |
| R105 | **潜在 CI 静默失效修复**：sync-english.yml 提交步骤守卫 `if: env.LLM_API_KEY != ''` 引用的 env 定义在另一 step 的 step 级 env——GitHub Actions 的 env 上下文不跨 step，条件恒为 false → 配了 key 也永远不会 commit 翻译产物（翻译跑了、文件留在 runner、静默丢弃）。修复：LLM_API_KEY 上移到 job 级 env（两 step 均可读），注释说明原因。YAML 双工作流校验通过。Commit 分批计划刷新（R101-R105 增量归批：状态文件→①、Unreleased→③、41 用例→④、extras→③） | ✅ |
| R106 | 新目标第 1 周期终检：41 用例 ×2 稳定全绿、compileall ×3、validate-all exit 0、`--check` 全部已最新、live 指标（coverage 0.09 / ACCEPT 1）正常；口径一致性复核——现存「31/15 用例」字样均在历史轮次记录内（保留原话），现行状态声明均为 41。R101-R106 六轮真实增量收口 | ✅ |
| R107 | **CLI 白名单运行时路由矩阵**（+4 用例，45 总）：静态清单测试之外新增子进程实测——agent.py 接受 new-proactive-report（R104 缺口的端到端验证）、tpm.py 接受 new-notice（落盘 inbox）、TASK/NOTICE（TPM 独占）被 agent.py 拒绝。附带修正：TestCLIWhitelists 断言统一去后缀比较（不再依赖白名单条目存储形态）；`json` 导入补入测试文件。45 用例 ×2 全绿 | ✅ |
| R108 | **live 实例链路健康复查 + 刷新**：发现看板/日志滞后于实际工作（dashboard 停在 2026-11-20 且迭代表缺 R58+ 阶段、双日志停在 R18/21 用例时代）——TPM 职责兑现：dashboard 迭代表补齐阶段七/八/新周期行、基线数字 45、风险节刷新（149 处改动、EN 全量已验证、6 批计划已至 R107）；tpm-log/kimi-log 追加 2026-11-28 节（枚举操作 Execute/Fix/Verify/Create）。刷新后 live validate-all exit 0、指标不变（0.09/1）、45 用例全绿 | ✅ |
| R109 | **practices 深检**：examples_en/ 缺英文索引页（CN 12 文件 vs EN 11）——新建 examples_en/README.md 全量翻译索引；顺带修复 CN 索引三处失实：① English 死链 `./README_en.md`（不存在）→ 指向 ../examples_en/README.md；② 「审查报告（reviews/）」标题引用已废除目录 → 加历史说明（v3.3.0 起按范式入 inbox/outbox）；③ 命名示范行声称 `TASK_..._PETER.md` 与实际文件名不符且按旧规范断言 ✅ → 改为归档原样文件名 + 旧规范历史说明（历史文件不回溯改名）。链接检查器两处 bug（lstrip 剥坏 `../`、`[2:]` 留前导斜杠）修正后全库 practices 35 条相对链接 0 断链。docs/ 复核：索引现行准确、4 条 governance-sharding 死链属已处置草图示意、docs/archive/ 故事自洽（R33 清理 + R78 处置 + CHANGELOG 历史记录保留） | ✅ |
| R110 | 扫描面收口评估：TPM 路由矩阵扩展（5 个剩余 wrapper 逐个子进程实测）判定为边际收益——转发机制已被 2 接受+2 拒绝用例证明、白名单成员已被静态测试全覆盖、逐类型创建逻辑已被 charterTool 矩阵覆盖，**有据跳过不注水**。剩余全部待办均为用户决策项（commit/push/LLM_API_KEY/topics/PROACTIVE_REPORT_008 批注）。第二周期 R108-R109 为最后真实增量，后续巡检若无新发现即如实报告 | ✅ |
| R111 | 决策提交流 + 验证面补漏：四项用户决策经 AskUserQuestion 正式提出（用户未作答，维持不 commit 政策）；补验两个未扫面——extras/ 残留（仅 changelog-automation，已裁断）+ wolf-judge 双语 README 结构对齐（CN 7/17 = EN 7/17 ✅）。记忆文件更新至 R110。**无新真实增量，如实报告** | ✅ |
| R112 | **6 批 commit 计划机器级 dry-run**（等待决策期间的去风险验证）：对工作区 151 条路径逐条归类 → 发现 2 个孤儿——`collaboration/ACTIONS.md`（已修改但 ③ 未列出）、`collaboration/archive/events/.gitkeep`（R33 幽灵目录删除无批归属）；修正 ③ 批清单后复跑：①18 + ②71 + ③21（含删除 2）+ ④5 + ⑤36 = 151，**0 孤儿、互斥成立**。计划达到「机器验证就绪」，用户答「提交」即可无损执行。分类器存于 .tmp-smoke/（gitignore 内） | ✅ |
| R91+ | 最后 10 轮收尾：临时物清理、终检、交付状态固化 | ⏳ |
| R90+ | 待用户决策（commit/push/CI key/topics）；自主项以真实增量为准继续 | ⏳ |
| R62 | AGENTS Commands 全条目实测收官：translate-en.py --check 无 key 可跑（exit 0，正确列出待翻译清单）；EN 核心文件手动同步状态确认（CI 重生成亦为英文，无实质问题） | ✅ |
| R63 | git 跟踪范围验证：live 证据文件（TASK_040 链归档 ×3、PROACTIVE_REPORT_008、日志、勘误）全部被跟踪待提交，符合「live 开放样板」定位 | ✅ |
| R64 | 第 3 次全链回归终检 | 见下方验证 |
| R62+ | 待用户决策（commit/push/CI key/topics）；自主项以真实增量为准继续 | ⏳ |

## 待办池（P2 以下，按优先级）

- [x] `collaboration/inbox/` 本地测试残留 TASK_001/002_GENERATED（已删除）
- [x] README/AGENTS/CHARTER/.gitignore 全部 reviews/ 残留（R4 清零）
- [x] live 数据 25/33/7 回填（R4）
- [x] `translate-en.py:19` 谎报依赖 requests（R101 复核：现行文案「无第三方依赖（标准库 urllib）」已准确，历史问题已消）
- [x] `extras/changelog-automation/generate.py` 未接入 CI（R103 裁断：刻意不接入——CHANGELOG 由 TPM 人工策展，首词映射只是草稿参考；定位已写进 generate.py docstring）
- [x] 归档标记日期格式已统一为 `%Y%m%d`（R20）
- [x] `_common.py` 局部导入收敛（R103：`classify`/`validate_all`/`archive_chain` 全部上提模块顶部，删除 `_archive_chain` 里指错目录的 `sys.path.insert`（插入 lib/ 但 archive.py 在 scripts/ 根，纯靠入口目录侥幸生效）；archive.py 无反向依赖无循环，charterTool 三态冒烟通过）
- [x] DECISION_008/025 勘误批注（R7）；DECISION 模板补「最终产物」强制引导（R30）
- [x] EN 已读标记约定已闭环：EN TPM.md 翻译含 `✅ read BY`，校验器 `_READ_MARKERS` 双语支持（R14/R16）
- [x] DESC 回退警告已实现（R2，desc_warning）

## 验证命令备忘

```bash
python -m unittest discover -s tests             # 回归基线（41 用例，含三副本同步守卫与翻译状态机）
python -m compileall -q collaboration/scripts    # 三副本各跑一次
python collaboration/scripts/validate-all.py     # 全量校验（exit 0 = 通过）
python collaboration-live/scripts/daily-check.py # live 治理指标（审查覆盖率等）
python collaboration/scripts/tpm.py TPM          # TPM 全览巡检
```

## Commit 分批计划（→ 6 批，待用户确认后执行）

| 批 | 内容 | 主要文件 |
|----|------|---------|
| ① | 脚本层修复 + new-todo/new-task-test + 导入收敛 + R101/R103/R104 脚本修复（翻译状态机/巡检误报/白名单补全） | collaboration/scripts/**（_common/naming/validate/actions/patrol/registry/daily-check/archive/agent/tpm/validate-all/validate-file/new-review-report/translate-en/README）、`.translation-state.json`（翻译状态种子，CI 同步提交） |
| ② | 三副本同步 + 模板 EN 用途行 + ACTIONS 填表指引 | collaboration_en/**、collaboration-live/templates/**、collaboration/templates/** |
| ③ | 文档一致性 + README 转化 + CONTRIBUTING + AGENTS + CHANGELOG 3.4.2 + Unreleased（R101-R109）+ 框架副本清理（archive/events 幽灵 gitkeep） | README.md、README_EN.md（删 README_CN.md）、AGENTS.md、CONTRIBUTING.md、CHANGELOG.md、docs/**、practices/**、extras/**、.gitignore、collaboration/README.md+CHARTER.md+REGISTER.md+**ACTIONS.md**+**archive/events/.gitkeep（删）**、collaboration_en/*.md |
| ④ | tests（41 用例）+ CI 双工作流 | tests/、.github/workflows/quality.yml、sync-english.yml、.github/ISSUE_TEMPLATE、.github/PULL_REQUEST_TEMPLATE.md |
| ⑤ | live 样板兑现 + 端到端链 + 勘误批注 | collaboration-live/README+CHARTER+PROJECT+dashboard+REGISTER+ACTIONS+scripts/**、archive/**、decisions/**、logs/**、outbox/PROACTIVE_REPORT_008 |
| ⑥ | release v3.4.2 | 版本号三处 + tag v3.4.2（git tag） |

> 用户说「提交」即按此执行；说「按你的判断」亦按此执行。
| R113 | **用户授权「提交」，6 批计划执行完毕**（与 R112 dry-run 逐批精确吻合，0 偏差）：① `06b7f78` 脚本层+状态文件（18）；② `937b702` 三副本同步（71）；③ `0a90e8e` 文档+根文件+2 删（21）；④ `edaeabf` tests+CI（5）；⑤ `5f8a89d` live 样板（36）；⑥ release 提交 + tag `v3.4.2`。运行时版本号（中英 README）此前已为 v3.4.2 无需改动。工作区清零 | ✅ |
