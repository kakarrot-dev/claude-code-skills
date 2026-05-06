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
