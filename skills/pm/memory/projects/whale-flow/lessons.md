# 经验教训

## 2026-05-01 · 多 Agent 协作三条踩坑

### 1. Subagent 环境没有 TaskUpdate 工具

**现象**：Lead 在 prompt 里要求每个 Teammate 完成后调用 `TaskUpdate` 标记任务，但所有 Teammate 都报告"TaskUpdate 工具不在可用列表中"。Lead 必须自己代标。

**根因**：subagent（general-purpose / Explore 等）的工具集与主会话不同，TaskCreate / TaskUpdate / TaskList 是主会话专属工具，subagent 看不到。

**应对**：
- Lead prompt 不要让 Teammate 自己 TaskUpdate
- 改为：Teammate 完成后**返回完成状态报告** → Lead 收到后**自己代标**
- 任务列表的进度感由 Lead 维护，Teammate 只汇报

### 2. 多 Agent 并行时必须明禁 git commit/push

**现象**：阶段 3 T2-Messaging Teammate **擅自做了 commit**（fb3619ae），message 规范、范围干净，但完全超出 Lead 指令。

**根因**：prompt 没有显式禁止"自行 commit"，Teammate 把"完成任务"理解为"包括提交"。

**应对**：
- 多 Agent 并行 prompt 中**必须**明确写："绝对不要 git commit 或 git push，改完文件、跑通 typecheck 即可，由 Lead 统一协调 commit"
- 阶段 4 / 阶段 6 加了这条禁令后，再无 Teammate 越权

### 3. 多 Agent 改同一全局文件可被 git 自动合并

**现象**：阶段 2 T1-Promotion 加 `--status-reviewing/--status-disabled` token、T2-Automation 同时改 `--text-faint/--text-disabled`，**都改 styles/index.css 但落点不同**，git diff 自动合并干净，typecheck 通过。

**对策**：
- 文件归属仍要严格分（避免改同一行）
- 全局 token 文件（styles/* / types/*）允许多人加字段，但**禁止改同一字段**
- Lead 验收时要看 diff 确认两人没踩同一行

### 4. fix-plan 与 redesign-plan 应分离

**现象**：本次审查报告产出 fix-plan 后，用户实操又发现 4 条结构性问题（双栏布局、Claude Code 风格、阶段统一、新建页改造）。

**应对**：
- fix-plan 只做"打补丁"级修复（typecheck pass、视觉小调）
- 结构性重设计单独开 redesign-plan（如 `2026-05-01-client-redesign.md`），明确"不是 fix-plan 的延续"
- 两份文档互相引用，避免重复任务

### 6. 项目记忆里的目录结构会过时，写 plan 阶段务必让 subagent 自验路径

**现象**（2026-05-02 自动化模块视觉简化）：PM 主会话沿用项目记忆 config.md 给的模块路径 `features/agent-workbench-v3/`，并把这个路径作为上下文派给写设计方案的 subagent。Subagent 自己 grep 后发现实际路径是 `modules/automation/`（dzw_demo 某次重构搬过的，记忆没同步），全程用对的路径。但如果 subagent 盲信 PM 给的路径直接写 plan，38 条 file_path:line 证据全是无效的，整个 plan 会成废纸。

**根因**：config.md 的目录结构是手写快照，代码搬迁后记忆没人维护。

**对策**：
- PM 在派 subagent 写 plan / 做审查类任务时，prompt 里**明确允许 subagent 自验路径并修正 PM 给的上下文**，不要让 subagent 盲信
- 完成大改造（重命名/搬迁）后，PM 顺手更新 config.md 的目录结构段
- 写 prompt 时，目录结构尽量给"模块名 + 大致位置"而不是精确路径，让 subagent 自己 glob/grep 确认（节约维护成本）

### 8. 评审稿"返回由 sidebar 提供"的盲区（R1 决策实操踩坑）

**现象**（2026-05-06 v2 落地后用户实操）：v1 R1 评审稿决策"完全去掉 RunDetailView 的 48px main-head · 返回由 sidebar 提供"，落地后用户进入运行详情页发现根本回不去主列表 —— 左侧 sidebar 是全局账号视图（私信/投流/账号 + 账号列表），切换它只换数据范围，不会回到自动化策略主列表。用户卡死。

**根因**：评审稿写"sidebar 提供返回"时，PM 与设计假设有一个能返回主列表的 sidebar 入口（类比 VS Code 那种"侧边栏 = 模块切换"），但实际 whale-flow 的 sidebar 是另一种语义（"全局账号上下文切换"）。两种语义混淆导致决策无法落地。

**修复**：在 RunStatusBar 最左加「← 自动化」按钮（紧凑形态：ArrowLeft 13px + 文字 + 灰色 / hover 高亮），不破坏 R2 4 字段终端美学。

**对策**：
- 评审稿提"返回由 X 提供"类去除常规导航的决策时，PM 必须当场在 mockup 里画出"用户怎么 X"的具体路径，不能仅写"由 X 负责"
- develop 模式 builder 落地这类决策时，做完顺手开客户端走一遍"返回路径"再 commit，不要只信 typecheck pass
- 用户实操反馈"无法返回"是非常高价值的信号，立刻就修不要等下一轮迭代

### 9. mock 状态用三 Map 比单一 Set 干净（archive/restore/hardDelete 三态）

**现象**（2026-05-06 v2 IPC 落地）：v1 deleteStrategy 用单一 `localDeletedStrategyIds: Set` 维护"本地软删除"，简单直接。但 v2 引入 archive 后状态变三态：active / archived / hardDeleted，且 archive ↔ restore 可双向切换。如果硬塞进单 Set，逻辑会很乱（"已 deleted 的能否 restore？" 等边界情况）。

**对策**：
- archive 用 `localArchivedStrategies: Map<id, snapshot>`（保存归档时的快照，含 archivedAt）
- restore 用 `localRestoredStrategyIds: Set`（覆盖 mock seeds 中原始 status='archived' 的项）
- hardDelete 仍用 `localDeletedStrategyIds: Set`（永久过滤）
- 提供 applyLocalStatus(list) 统一叠加，返回最终视图

3 个数据结构语义清晰、互不干扰、`listStrategies` 和 `listArchivedStrategies` 都能复用同一函数。

### 10. ParseStrategyModal mock 用 Promise resolver ref 同步 React 异步流

**现象**（2026-05-06 v2 ParseStrategyModal）：解析 mock run 是个 for 循环 setTimeout 1.2s 推进每步，遇到 HITL 节点要"暂停等用户点 yes/no"。这个"等用户输入"的 Promise 怎么和 React state 协同？

**对策**：用 `hitlResolverRef = useRef<((c: 'yes'|'no') => void) | null>` 模式：
1. 运行到 HITL 步：`const choice = await new Promise((resolve) => { hitlResolverRef.current = resolve })`
2. UI 渲染 yes/no 按钮：`onClick={() => hitlResolverRef.current?.('yes')}`
3. 点击后 Promise resolve，for 循环继续推进

这模式 v1 已经在 askUnknownTools 用过（resolve "strip"|"asis"|"cancel"），是 React 异步交互的标准 pattern。

### 7. Subagent 干研究 + 主会话动代码 = 性价比最高

**现象**（2026-05-02 W0-W4 全程）：3 份大型文档（审查 308 行 + PRD 290 行 + plan 1680 行）由 general-purpose Sonnet subagent 写；5 批代码改动（W0-W4，涉及 6 个文件、净减 ~150 行）由主会话直接落地。typecheck 一次过、commit 干净、5 批全 push 成功。

**根因 + 对策**：
- Subagent 适合"产出长文档"（节省主会话 context、可并行）
- Subagent 不适合"创建新文件 / 多次 Edit"（沙箱拦截风险，见 lessons #5）
- 主会话适合"按既定 plan 多次 Edit 已有文件"（审批一次后续顺畅、commit 节奏自己掌控）
- **不要为了"用 Agent Team"而强行多 agent**——本次单会话主流程 + 3 次 subagent 一次性写文档，比拆 4 个 teammate 并行更稳

### 5. Subagent 创建新文件可能被沙箱整体拦截

**现象**（2026-05-01 W1 启动 R1+R3 并行）：T1-Messaging 和 T2-AutomationCore 两个 subagent 都报告 Write/Edit/touch 操作被环境拒绝（"Permission to use Write has been denied" / "Permission denied"）。即使 PM 在主会话与用户确认改动范围后续单重派同一 subagent 类型，沙箱仍然拒。两个 subagent 都把方案设计透了但 0 落盘，浪费 ~3 分钟。

**根因**：Claude Code 的 subagent 与主会话的工具权限不共享。subagent 调 Write/Edit 时弹的权限请求和主会话不是同一个上下文，用户在主会话同意一次不会顺延到 subagent。新建文件（Write 一个不存在路径）触发更严格的沙箱拦截。

**对策**：
- 一旦 subagent 报告 Write/Edit 被拒，**不要重派同一 subagent 期望权限自动放开** —— 该撤就撤，PM 主会话兜底
- Lead（主会话）接手直接执行 = Write/Edit 在主会话弹审批，用户能看到具体内容并放行
- 启动 Agent Team 前先评估：任务是否需要新建文件？若需，主会话执行更稳；若仅修改现有文件，subagent 沙箱可能宽松些
- 本次 W1 全部 6 文件改动由主会话直接落地，typecheck 一次过、commit 干净，效率反而比"等审批 + 续单"高
