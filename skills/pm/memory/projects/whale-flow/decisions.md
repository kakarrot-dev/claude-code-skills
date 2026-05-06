# 技术决策记录

## 2026-04-27 · 本轮迭代选定"选题调研"作为 SOP 体验突破口

**背景**：自动化模块已完成 Phase 1~4 通用能力（agent loop、SOP 编辑、HITL、运行时），但产出体验还停留在"通用聊天 + 工具折叠"层级，没有针对具体场景做专属交互优化。

**决策**：以"选题调研"（topic-research）为第一个端到端体验打磨场景。

**理由**：
- 已有产品定义文档（`选题调研-sop.md`）作为锚点
- 已有内置 SOP（`builtin-sops/topic-research.ts`）和后端工具链（xhs.suggest / xhs.search-notes / xhs.fetch-comments / whale.comment-analyze / whale.topic-generate）
- 5 步流程清晰，每步有明确产出，适合做"步骤化"可视化展示
- 包含 HITL 标签审核环节，可同时打磨 HITL 交互
- 最终产出（8-12 条选题方向）是高价值业务产出，能直接对外演示

**影响范围**：
- AutomationList 启动入口（变量收集）
- RunDetail 执行过程（步骤化展示 + 中间产物可视化）
- HITL 标签审核（专属三栏交互）
- 完成态产出（选题卡片化）

## 2026-04-27 · 直接改组件而非先做静态原型

**决策**：跳过静态 HTML/Figma，直接在 demo_dzw 分支上改 React 组件，本地启动客户端验证。

**理由**：
- 用户明确要求"可以本地运行客户端查看效果"
- 自动化模块已有完整的运行时 + mock 数据，改组件即可看效果
- 静态原型多一层翻译损耗

**约束**：
- 不破坏 Phase 1~4 已有的通用 SOP 能力（其他 SOP 仍走通用 RunDetail）
- 选题调研专属 UI 通过 `builtinKey === 'topic-research'` 判断切换，不影响通用路径

## 2026-04-27 · 采集交互方案选 A（Webview 内嵌 + 注入脚本），但 demo 阶段不接真浏览器

**背景**：原 mock-script 第 1 步「数据导入」假定数据前置完成，用户根本没参与"去小红书圈选笔记/评论/下拉词"这个核心业务动作；用户反馈"客户端上没体验过这种交互"。

**最终决策**：方案 A（独立 BrowserWindow + DOM 注入浮层 + 用户圈选投递）。但 demo 阶段**只做渲染层可点击交互**，不接真浏览器、不改 hermes-runner 工具协议。

**6 条骨架决策（全部通过）**：
1. 窗口形态：独立 BrowserWindow（demo 阶段用 React 模拟"假浏览器窗口"组件 BrowserMockWindow）
2. 浮层 UI：DOM 注入式 checkbox + 右下"投递这批"悬浮按钮
3. 投递粒度：批量按钮（用户勾完一批再投，能反悔）
4. 工具协议：渲染层驱动 + 工具变查询（demo 阶段直接用 mock-script 编排，跳过 hermes-runner 改造）
5. 第一阶段范围：第 2-4 步采集真实化（demo 阶段全 mock 但交互真实）
6. 账号绑定：复用现有账号体系（demo 阶段用模拟账号下拉框）

**Demo 阶段重心调整（用户三次澄清后）**：
- 砍掉真实浏览器接入（阶段 B）和 hermes-runner 工具协议改造（阶段 C）
- 只做渲染层可点击 demo（阶段 A），数据全部 mock
- 验收标准是"演示用户操作流程 + 业务流程"，不是"真实采到数据"

**理由**：
- demo_dzw 是产品验证分支，先用可点击原型验证体感，再投入底层真实化
- 底层能力（chrome-launcher CDP / Runtime.addBinding / hitl 阻塞协议）已就位，等体感方案确认再做真实接入风险小
- 用户明确说"技术方案和架构无需关心"

**影响范围**：
- 流程步骤从 4 步扩展为 6 步：扩词（用户驱动）→ 抓笔记（用户驱动）→ 挖评论（用户驱动）→ AI 分析 → 标签 HITL → 生成选题
- 新增 BrowserMockWindow 组件（模拟小红书浏览器，含浮层 UI + 投递按钮）
- types.ts 步骤枚举从 4 步扩展为 6 步
- mock-script.ts 拆分采集步骤，每步等用户投递再推进
- DataPoolCard 改造为"分组显示已投递的笔记/评论/下拉词，可重采"

## 2026-05-01 · 客户端 dzw_demo 全量产品体验审查 + 修复实施

**触发**：用户在新一轮重构（多账号驾驶舱 + 渲染层 shell）后要求做客户端全量产品体验审查（纯产品视角，不看技术架构）。

**产出文档**：
- `docs/superpowers/reviews/2026-05-01-client-dzw-demo-review.md`（审查报告，56 条问题：6 P0 / 28 P1 / 22 P2，370 行）
- `docs/superpowers/plans/2026-05-01-client-dzw-demo-fix-plan.md`（fix-plan，47 任务 + 14 P2 长尾，分 8 批次，608 行）
- `docs/superpowers/plans/2026-05-01-client-redesign.md`（**重设计 plan**，4 任务 R1-R4，424 行 —— 用户实操后追加的结构性问题）

**实施进度**：
- 阶段 1（P0 阻塞）：6 任务 / 4 commit · 已完成
- 阶段 2（色板 + 数据可信度）：9 任务 / 4 commit · 已完成
- 阶段 3（占位 UI 清理）：7 任务 / 4 commit · 已完成
- 阶段 4（HITL + 上手友好度）：11 任务 / 4 commit · 已完成
- 阶段 6（P2 长尾）：11 任务 / 3 commit · 已完成
- **累计 44/47 任务完成 · 19 个 commit 全部 push 到 origin/dzw_demo**

**3 项 fix-plan 跳过**：
- P2-S07 全局通知中心：阶段 3 已引入 sonner Toaster，等同实现
- P2-M03 ConversationList 筛选：阶段 3 已做 popover，等同实现
- P2-P02 效果指标行业基准：依赖业务方提供基准数据，本轮跳过

**重设计 plan 关键决策（2026-05-01 用户拍板）**：
1. 私信 → 业界 IM 主流双栏布局（List 320px + ChatView flex-1），一并解决"进入会话出不来"+ 切换跳变 + 上下文断裂三个问题
2. RunStream → Claude Code / Codex 终端式对话流：去卡片、去多色 icon，仅保留 ● 状态点 + ▾ 折叠两种符号；HITL 唯一例外强调；时间戳 hover 显示
3. 阶段统一组件 `<StageBlock>`：固定四字段（思考/工具/参数+结果/产出），允许缺省，紧凑/完整两种模式，复用在 PlanStepList / RunStream / RunResultPanel 三处
4. 新建页四区结构：元数据 + Markdown 编辑器（含 .md/.txt 上传）+ Live Preview（用 StageBlock）+ 执行设置面板（手动/定时/事件，进阶区折叠）

**重设计 plan 当前状态**：4 个任务 R1-R4 全部落地（2026-05-01 单日完成 W1-W3 全部）。

**落地 commit 链**：
- `753647e1 docs(plan): 新增客户端 dzw_demo 重设计 plan(R1-R4)`
- `78c0cc9c feat(client): W1 落地 R1 双栏布局 + R3 StageBlock 统一组件`
- `02fa5281 feat(client): W2 落地 R2 RunStream 改 Claude Code 风格`
- `b8296c31 feat(client): W3 落地 R4 新建页 Markdown 编辑器 + 执行设置面板`

**W1 关键执行决策**：
1. **Agent Team 改 Lead 主会话兜底**：原计划 T1-Messaging + T2-AutomationCore 并行，但两个 subagent 都被沙箱拒绝 Write/Edit/touch 新文件（即使经 PM 与用户确认范围、subagent 续单仍被拒）。Lead（主会话）接手直接执行，typecheck 一次过，6 文件 ~400 行净增。
2. **StageBlock 接口扩展**（超出 plan，但落地必需）：加 `outputSummary?` 解决 ReactNode + 紧凑模式的摘要回退；加 `extra?: ReactNode`（标题行右侧）+ `footer?: ReactNode`（完整模式 body 末尾）让 PlanStepList 这种业务字段较多的复用方有挂载位（风险/检查点/禁用按钮挂 extra；capabilities + 数字参数编辑挂 footer）；`needs_input` 黄色左边框强调**未在 StageBlock 默认加**，留 R2 容器层处理保持组件中性。
3. **PlanStepList 改造采用「外壳 + StageBlock」结构**：外层 div 保留 `rounded-xl border bg-state-hover` 卡片皮，内层用 StageBlock 渲染骨架——既统一了视觉语言（DOT + title + 思考字段），又不丢编辑能力。disabled 态用外壳 `opacity-50` 表达。
4. **ConversationList 双栏化新增选中态高亮**（plan 未提，但双栏必备）：`bg-state-active`，否则左栏切会话后看不出当前选了哪条。
5. **ChatView 空态拆两层**：`!selectedConversationId` → Inbox 图标 + "从左侧选择会话" 引导态；id 存在但 conversation/account 找不到 → 保留"数据异常"提示。

**W2 R2 关键执行决策**：
1. **事件聚合 → 阶段化**：在 RunStream 内做 `aggregateStages()` 把原子事件（step.start/end / tool.call/result / llm.message / error / hitl.resolve）聚合为 Stage[]，每阶段一个 StageBlock。step 之外的事件落到 `__free_*` 虚拟阶段（标题"运行细节"），避免事件丢失。
2. **StageBlock helper 升级为 export**：`formatStageDuration` / `stringifyStagePayload` / `StageCollapsibleCode` 三个内部函数 export 给 RunStream 工具行复用，保持视觉语言一致；StatusDot 仍内部封装。
3. **HITL 唯一强调样式**：外层容器加 `border-l-4 border-status-stale`，StageBlock 通过 `needs_input` status 自动给黄 ●（复用 R3 已有 token），`PendingHitlInline` 文字开头"等待你确认 · {title}"。浮标配色由原 violet 改 `status-stale` 与 HITL 强调对齐，认知更统一。
4. **时间戳 hover 显示**：每个 Stage 外层用 `group` 包，时间戳 absolute 定位 + `opacity-0 group-hover:opacity-100`。不污染 StageBlock 接口。
5. **错误降级**：原 `ErrorNode` 红底卡片改为 `ErrorLine`（行首红 ● + 红字），放在 Stage footer 末尾，与 plan "去花哨" 一致。LLM 渐变图标节点取消，思考改为纯文本进入 thought 字段。

**W3 R4 关键执行决策**：
1. **CreateStrategyView 改为长滚动三段式**：原是 grid 2 列（左输入区 / 右预览），改为元数据 → 编辑器+预览（grid 2）→ 执行设置 三段长滚动。`max-w-6xl` 容器，每段独立卡片皮（`rounded-xl border bg-surface`）。
2. **Markdown 编辑器轻量化**：用 textarea + 上传按钮（`<input type="file">` 程序化触发） + 拖拽监听（drag-and-drop overlay），不引第三方编辑器。底部实时显示「字数 / 步数」（步数取自 preview.steps.length）。
3. **执行设置抽出独立组件**：`StrategyExecutionSettings.tsx` ~520 行，承载 trigger 三选 + schedule（daily/weekly/monthly/cron 子区，weekly/monthly 用 `<select>` 选 weekday/day + time input）+ event（多 checkbox + scope all/指定）+ accountBinding（any/single/none）+ 进阶区折叠（timeout/hitl 超时/重试/通知/runtime variables）。这样未来其他地方需要"配置执行方式"可以复用。
4. **types 加默认值常量**：`DEFAULT_STRATEGY_EXECUTION` / `DEFAULT_STRATEGY_ADVANCED` 直接 export 供 CreateStrategyView 使用，避免新建/编辑模式各自硬编码默认值。
5. **mock 三种执行方式各示一例**：stg_dm_welcome（event new_message）/ stg_promo_alert（schedule daily 14:55）/ stg_unreplied_followup（manual）—— 直接对应 plan 验收点"内置 3 个示例策略各演示一种执行方式"。
6. **upsertStrategy 本地 fallback 同步携带 execution/advanced**：避免 IPC 桥不可用时（demo 环境）字段被吞。

**未做但已规划的独立排期**：
- 选题调研专属体验（fix-plan 批次 7）：BrowserMockWindow + 注入式 checkbox + 投递浮层等，独立排期，需另开 plan
- 定时/事件触发的运行时实现（hermes-runner 改造）：本轮仅交付 UI + 数据结构，运行时尚未接通——R4 plan 已明确"不在本 Plan 范围"
- 执行设置面板未来扩展项：boundAccountId 接真实账号选择器（demo 阶段是裸 input id）、runtime variable 默认值类型校验（目前 default 是 string）

## 2026-05-06 · 自动化模块新增工具/智能体管理（spec + plan，未实施）

**触发**：用户作为 PM 提"自动化模块增加工具/智能体管理 + SOP 编辑器 @ 调用 + 执行时调用 + 增删改查"。明确"只画原型，主要是布局/UI/交互体验，不要让我涉及技术相关的部分"。

**产出文档**：
- `docs/superpowers/specs/2026-05-06-automation-tools-agents-design.md`（spec 522 行 / 11 节 + 附录 / commit `3b23726e`）
- `docs/superpowers/plans/2026-05-06-automation-tools-agents.md`（plan 2718 行 / T1-T14 / commit `9343c7ef`）

**关键产品决策（用户全程主导，brainstorming 5 题敲定）**：
1. **「智能体」概念收敛为"提示词约束的分析角色"**——不调工具、不进 agent_loop、单轮 input → output 自由文本。用户第一题就砍掉了"智能体调工具"这层复杂度
2. **智能体字段砍三项**——用户砍 model（统一系统默认）/ examples / avoidList。剩 4 必填（name/displayName/description/systemPrompt）+ 3 进阶（temperature/maxTokens/outputFormat）
3. **入口 IA 选 A 方案**——automation 二级 tab（策略 / 工具 / 智能体），不动顶层 IA
4. **列表布局 X 方案**——三 tab 并列 + 单列行列表（跟 AutomationHome 一致）
5. **表单 F2 全屏整页**——仿 CreateStrategyView 长滚动多段
6. **@ 菜单 M2 上下分组**——智能体段在上、工具段在下，过滤时空段隐藏
7. **RunStream R1 同级最克制**——紫色 ● + 紫色 badge 与工具同级行式，跟 Codex 风一致
8. **数据全 mock**——渲染层 Zustand 内存 + builtin seed，刷新即重置（demo 阶段不接 NeDB / IPC / hermes-runner）

**Brainstorming 阶段重要经验**：
- 用户中途明确表态「不要让我涉及技术相关的部分」之后立刻补了一条 feedback memory（`feedback_no_tech_questions_in_prototyping.md`）+ MEMORY.md 索引。之前虽然有 user_role.md，但执行时仍违规问了 M1/M2/M3 持久化方案，需要更具体的矫正条
- 全程用 Visual Companion 浏览器画 mockup（http://localhost:52404），ASCII 缩略图 + 三方案对比 + 推荐项的形态比纯文字效率高很多
- 5 题（智能体定义 / 字段裁剪 / 入口 / 列表 / 表单 / @ 菜单 / RunStream）敲定核心 UX，最后一屏总览 4 屏体验链路 + 决策汇总表，用户一句"通过"完成验收

**Plan 设计要点**：
- 14 个 task，每个 task 含完整代码块、命令、预期输出
- 资源类型 + 2 store + 2 编辑页 + 2 列表页 + 通用行组件 + tabs 容器 + @ 菜单升级 + agent-step Message kind + mock 演示 + 集成自测
- store 单测：agents-store 7 case / tools-store 7 case（含内置项字段保护）
- agent-step Message kind：扩展 `eventsToMessages.ts` 联合类型 + `MessageFlow.tsx` 紫色 ● 渲染分支
- mock 端到端演示链路：搜笔记 → 拉评论 → 选题分析师 →（紫色 ●）→ 输出 12 选题方向

**未做但已规划**：
- hermes-runner 改造识别 agent 概念 — 本轮渲染层 mock 满足 demo
- NeDB 落库 — 等 plan 落地体验后再决定升级
- 智能体多轮对话 / 调工具 / MCP 协议接入 / 配额计费 — 明确不做

## 2026-05-02 · 自动化模块视觉简化 W0-W4 全程落地

**触发**：用户实操 W1-W3 后认为"整个自动化模块从列表到新建到执行 太花里胡哨了"，要求对齐 Codex / Claude Code 终端纯文字风。HITL 简化为 yes/no。

**用户身份对齐**：小红书运营 PM 视角；核心场景 = 整理 SOP 文档 → 大模型理解 → 调用工具/技能/外部 API 执行。

**产出文档**：
- `docs/superpowers/reviews/2026-05-02-automation-simplification-review.md`（专项审查 308 行 / 38 条问题，按 列表/新建/执行 三组归档）
- `docs/requirements/2026-05-02-automation-simplification.md`（PRD 290 行，含 §4.2 状态语义表 + §5 HITL yes/no 规则 + §6 V1-V8 视觉系统约束 + §7.2 24 条验收清单）
- `docs/plans/2026-05-02-automation-simplification-design.md`（设计方案 1680 行，W0-W4 五批，每节 before/after className 完整对比）

**实施进度**：W0-W4 全部完成，5 个 commit 全部 push 到 origin/dzw_demo。

**5 个 commit**：
- `db6a57f0 refactor(automation): W0 落地 run-status 状态色/标签常量增补`（running.dot → bg-accent，去 animate-spin/animate-pulse；新增 STATUS_DOT_COLOR / STATUS_LABEL）
- `1f1e09e2 feat(automation): W1 落地列表三段重组(进行中/待运行/已完成)`（删运行横幅+策略二列网格 → 三段行列表；needs_input 黄 ● + 行尾 →；失败混入已完成不单独分组）
- `963236a4 refactor(automation): W2 落地列表卡片瘦身`（净减 225 行：删 BookOpen/Search icon + 死代码 StrategyCard/Section + ExamplesGuide 瘦身）
- `efc5767e refactor(automation): W3 落地新建页降噪`（4 文件：CreateStrategyView 元数据/编辑器去外层大卡 + StrategyExecutionSettings 全选中态去 bg-accent-soft + PlanStepList 步骤改左边框 + PlanConfirmDialog 高风险警告纯文字化）
- `ecc4807b feat(automation): W4 落地执行页收口 + HITL 简化为 yes/no`（RunDetailView 顶栏状态去 chip + 进度去独立区合并到 h1 末尾；RunStream HITL inline 固定 2 按钮 + 三档 fallback 兼容协议；RunResultPanel CheckCircle2/XCircle → ●/✕；ErrorLine 单行化）

**关键产品决策**：
1. **状态分类方案 A**（用户拍板）：进行中（含 hitl_pending 黄 ●，不单独分组）/ 待运行（schedule + event + manual_ready）/ 已完成（succeeded + failed/cancelled 混排，不单独红色分组）
2. **HITL 协议向后兼容**：UI 层固定取 hitl.options 前 2 项；0 option → 默认确认/拒绝；1 option → options[0] + 跳过；≥2 option → 前两项；多余 options 本轮不展示，留给"更多动作"扩展
3. **进度纯文字化**：去掉绿色进度条独立区，进度直接挂到策略名末尾 `策略名 · 3/10`
4. **失败 cancelled 混入"已完成"**（不单独红色分组）：避免红色堆积造成视觉焦虑
5. **listRecentRuns 接口未实装** → 已完成分组本轮 mock 空数组，TODO 标注待接入
6. **W1 后 StrategyCard / Section 死代码**：W2 直接清理（净减 225 行），不保留 unused

**关键执行决策**：
1. **节奏 (c) + (b)**：W0/W2/W3 自动连推不打扰，W1（列表骨架）+ W4（HITL）暂停验收；每批 commit + push
2. **主会话直接落地**：5 批改动全部主会话执行，typecheck 一次过，不派 subagent（参考 lessons.md W1 经验：subagent 对新建/Edit 经常被沙箱拒）
3. **Subagent 仅用于研究类任务**：审查报告 + PRD + 设计方案 3 份大型文档由 general-purpose subagent (Sonnet) 写，节省主会话 context
4. **路径修正**：plan 写作阶段 subagent 自己识别出当前模块路径是 `modules/automation/` 而非项目记忆里的 `features/agent-workbench-v3/`，本次顺手更新 config.md
5. **cancelled XCircle 颜色 bug 顺手修**：原代码 cancelled 用 text-accent（蓝），W4 统一改为 text-status-error（红），与 PRD 状态语义表一致

**未做但已规划**：
- 选题调研专属体验、hermes-runner 定时/事件触发运行时——独立排期
- 列表"已完成"接入真实 listRecentRuns 接口——本轮 mock 空数组
