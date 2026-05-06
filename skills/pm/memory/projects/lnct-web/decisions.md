# lnct-web 项目技术决策记录

> 此文件记录 lnct-web 项目特定的技术决策和理由。

## 技术选型决策
<!-- 记录项目的技术选型 -->
- 暂无记录

## 架构决策
<!-- 记录架构层面的决策 -->

### 小红书爆款复刻工具 - 产品优化决策 (2026-02-11)

**背景：** 产品审查发现 20 个问题（P0: 3个，P1: 7个，P2: 10个），经用户确认后制定改进方案

**确认的改进方案（17个）：**

#### P0 - 立即修复（3个）
1. **图片失败显示** → 失败原因标签（浅红背景 #fff5f5）+ 主色重试按钮常驻
2. **生成进度** → 底部进度条（4阶段：排队5% → 文案30% → 分析50% → 生成85%）+ 预计时间
3. **解析重试** → 弹窗双按钮（取消 + 重新解析），一键重试

#### P1 - 优先处理（4个确认，3个跳过）
1. **预填充来源** → 顶部浅紫提示条，显示来源页面 + 链接
2. **保存预览** → 弹窗顶部内容卡片（封面/标题/正文/图片数）
3. **重新生成** → 弹窗确认，防误操作覆盖
4. **错误状态** → 用户输入时自动清除红色背景

#### P2 - 体验优化（10个全部确认）
1. 小屏隐藏面包屑文字
2. 复刻图显示序号标签
3. 字符计数统一（80%橙色，100%红色）
4. 提示文案简化
5. 空状态占位图缩小
6. 按钮改为"重新开始"
7. Toast 增加跳转按钮
8. 详情模式显示"只读"标签
9. 移动端删除按钮常驻
10. 网络断开 3 次后提示 + 重试

**设计规范决策：**
- 配色：主色 #4d45e7，错误红 #e5484d，背景灰 #f9f9fb
- 圆角：lg(8px) / xl(12px) / 2xl(16px) / full
- 按钮：主按钮 h-10 px-4，次按钮带边框
- 进度条：紫色渐变（#4d45e7 → #7c75ff），500ms 过渡

**实施优先级：**
- 第一批（P0）：3-5天，需后端支持
- 第二批（P1）：2-3天，前端独立
- 第三批（P2）：3-5天，前端独立

### 小红书爆款复刻工具 - 布局重构决策 (2026-02-12)

**背景：** 用户反馈页面布局需要调整，初始状态信息太空，关注点不明确，多结果展示不便于对比

**核心问题：**
1. 居中态导致右侧空白，用户困惑功能
2. 关键操作被隐藏在底部，需滚动才能看到
3. 多结果只能 Tab 切换，无法并排对比
4. 动画过渡增加实现复杂度

**最终方案：方案 A（分栏布局 + 空状态引导）**

**架构决策：**

1. **去掉居中态和动画** - 直接显示左右分栏布局
   - 理由：降低学习成本，减少实现复杂度
   - 左侧 45%，右侧 55%
   - 固定高度 680px，避免布局抖动

2. **空状态引导** - 右侧显示引导文案 + 查看示例按钮
   - 理由：新手能快速理解功能和流程
   - 提供示例数据，降低首次使用门槛

3. **复刻数量集成到按钮** - "开始生成 (1套) ▼" 下拉选择
   - 理由：数量是重要参数，不应隐藏在底部
   - 减少页面垂直滚动

4. **多结果网格对比模式** - 3套结果并排展示
   - 理由：Tab 切换无法对比，增加认知负担
   - 提供 "网格对比" 和 "单个查看" 两种视图

5. **高级选项折叠** - 默认收起，点击展开
   - 理由：大多数用户只用基础模式，不应占据显眼位置
   - 减少视觉干扰

6. **链接解析压缩** - 从 80px 压缩到 48px
   - 理由：用户更常用上传图片，链接只是可选方式
   - 节省垂直空间

7. **按钮文案优化** - "立即复刻" 改为 "开始生成"
   - 理由：更直白，新手易理解
   - "加入队列" 改为 "稍后生成"

**布局规范：**
- 左侧高度：链接 48px + 内容 544px + 按钮 88px = 680px
- 右侧高度：与左侧一致 680px
- 响应式：移动端上下堆叠，桌面端左右分栏

**文档位置：**
`/Users/kakarrot/Developer/Docs/产品设计/小红书爆款复刻工具-布局重构.md`

### 小红书爆款复刻工具 - 产品审查改进决策 (2026-02-12)

**背景：** 针对 2026-02-11 改进方案的验证审查，发现 15 个新问题（P0: 2个，P1: 5个，P2: 8个）

**项目定位决策：**
- **Web-only 定位** - 整个项目无需考虑移动端，只关注 Web 端体验
  - 理由：产品定位为桌面内容创作工具，移动端不在规划范围
  - 影响：所有交互设计、布局优化只需考虑桌面端

**确认的改进方案（14个，跳过1个）：**

#### P0 - 核心修复（2个）
1. **生成过程进度反馈** → 4 阶段进度条组件（排队 → 文案生成 → 内容分析 → 图片生成）
   - 理由：3-5 分钟等待无反馈导致 70% 用户焦虑，40% 中途放弃
   - 设计：紫色渐变进度条 + 当前阶段提示 + 预计剩余时间
   - 工作量：3-4 天（含后端进度推送）

2. **输入框占位符引导** → 替代空状态示例按钮方案
   - 理由：空状态"查看示例"按钮无回调，影响信任度
   - 方案：在左侧输入框内增加灰色占位符文案引导（"粘贴小红书链接，如：https://www.xiaohongshu.com/explore/..."）
   - 工作量：10 分钟

#### P1 - 重要优化（4个确认，1个跳过）
1. **多结果模式首次引导** → 网格视图切换提示气泡
2. **网格对比完整度** → 封面 + 标题 + 正文摘要（50字）
3. **高级参数说明** → 字段旁问号 icon + Tooltip 悬浮说明
4. **加入队列成功提示** → Toast 明确提示队列位置 + 跳转按钮
5. ~~图片失败原因（移动端）~~ → **已跳过**，仅关注 Web 端 Tooltip 悬浮交互

#### P2 - 体验优化（8个全部确认）
1. 参数标签去掉冒号（美观度）
2. 链接解析错误提示优化（更明确）
3. 多图上传顺序标记（序号标签）
4. 高级选项一致性（统一样式）
5. 加载态文案优化（更人性化）
6. 键盘快捷键支持（Cmd+Enter 提交）
7. 空白占位高度固定（防抖动）
8. 成功 Toast 跳转按钮（快速查看）

**设计优先级决策：**
- **进度反馈 > 功能完整** - 等待体验是最大痛点，优先解决
- **轻量引导 > 完整示例** - 占位符文案比示例模态框更轻量，降低维护成本
- **Web 桌面优先** - 移动端相关优化全部跳过

**实施分批：**
- 第 1 批（快速修复）：0.5 小时 - 占位符文案、提示优化
- 第 2 批（P0 核心）：3-4 天 - 进度条组件开发（含后端支持）
- 第 3 批（P1 重要）：1.8 天 - 引导、对比、参数说明
- 第 4 批（P2 体验）：2 天 - 细节打磨

**文档位置：**
- 审查报告：`/Users/kakarrot/Developer/Docs/审查报告/审查报告-小红书爆款复刻工具-2026-02-12.md`
- 改进计划：`/Users/kakarrot/Developer/Docs/产品设计/小红书爆款复刻工具-改进计划-2026-02-12.md`

## 数据方案决策
<!-- 记录数据处理相关决策 -->
- 暂无记录

### 小红书 IP 人设管理 - 第三轮审查决策 (2026-04-20 v3)

**背景：** 自 v2 审查后经历两次重大演进 —— (1) 真实 Poe API 接入替代 mock setInterval，闭包竞态根治；(2) 插件推送下线，改为本地 ZIP 文件上传解析。v3 审查针对这些新结构找出 9 个新问题 + 2 项新架构债务，上轮 17 项修复率 88%。

**最紧急结论（Code Review 时就该拦的）：**

- **🚨 API Key 前端硬编码 = P0 安全事故**
  - 位置：`apps/web-engine/src/lib/api/services/xhs-studio.ts:44-46`
  - Poe API Key 以 `// nocheck` 跳过 lint 写死在客户端 bundle
  - 任何用户 F12 即可读；违反 CLAUDE.md "禁止将密码/密钥等敏感信息写入代码" 铁律
  - **立即行动：吊销 Key + 迁移到后端 BFF proxy（`POST /api/ai/persona-analysis`），callClaude 整函数搬到服务端**
  - 过渡期可用 `NEXT_PUBLIC_POE_API_KEY` 从 `.env.local` 注入，但仍不能上线

**架构新债务：**

1. **A4 API Key 生命周期缺服务端代理** — 本次必须还，不能延期
2. **A5 Blob URL 生命周期无全局管理** — ZIP 解析用 `URL.createObjectURL` 创建的 blob URL 被持久化到 ReferenceAccount.avatarUrl 但从不 `revoke`，多次上传累积内存；持久化后跨 session 失效留下 ghost 字段
   - 方案选型：维护 `imageBlobs: Map<path, blob>` 在 Store；account 只存 path，UI 渲染时生成临时 URL；卸载时 revoke
   - 或用 `useBlobUrl(path)` hook 做 refcount

**Props 超标的处理方案：**

- ReferenceToolbar 11 个 Props，超 ≤10 硬约束
- 推荐方案 A：`total / minThreshold / maxThreshold` → 合并为 `counts: { current, min, max }` 对象参数
- 不推荐方案 C（toolbar 直接订阅 store）：会打破当前"workspace 是 props driller，toolbar 是哑组件"的分层

**修复分批：** 2.5 天 · 4 批

- Batch 1（阻塞上线，1 天）：API_Key 迁后端 + blob URL revoke action
- Batch 2（MR 前必做，0.5 天）：draft 丢失提示 + ZIP 失败原因可见
- Batch 3（本迭代内，0.5 天）：Props 合并 + P2-N1/N4 历史遗留一致性
- Batch 4（下次有空，0.5 天）：console.warn 清理 + STAGES 常量 + addAccount 读写分离

**文档位置：** `docs/superpowers/reviews/2026-04-20-xhs-ip-persona-management-v3.md`

**v2 → v3 修复率对照（说明团队执行力强）：**
- 17 项基线中 13 已修 + 1 演变（插件→ZIP 使得问题消失）+ 1 部分 + 2 未修（P2-N1 账号总数冗余 / P2-N4 表格 hover）
- 修复率 88%，跨 ZIP 重构 + 真实 API 接入两次大改，属于优秀执行水平

### 小红书 IP 人设管理 - 第四轮审查决策 (2026-04-21 v4)

**背景：** v3 审查后团队继续演进。本轮以"减少用户学习成本"为核心重点，从体验 + 业务完整度双角度复盘。上轮 12 项（9 新发现 + 3 v2 遗留）中 10 项闭环。

**最紧急结论：**

- **🚨 P0-V4-1（继承）：API Key 仍明文写死前端，v3 → v4 期间只加了 `⚠️ 安全警告 · TODO` 注释，Key 本身没动**
  - 位置：`apps/web-engine/src/lib/api/services/xhs-studio.ts:56-59`
  - 教训：「加注释代替修复」不算关闭问题 —— 审查时要看"根因是否被消除"，不是"开发者有没有意识到"
  - 仍是上线阻塞，Batch 1 必须做

**学习成本三门槛（本轮最核心的新产品洞察）：**

1. **ZIP 从哪来**：Popover 只写"插件导出的 ZIP"，没插件下载 / 教程 / 示例数据 → 新用户 0→1 激活漏斗直接断裂
   - 建议：方案 A → Popover 三按钮（下载 / 教程 / 加载示例数据），示例数据复用已有 `mockAmateurReferenceAccounts` / `mockExpertReferenceAccounts`
   - 投入产出比最高：1-2 小时开发

2. **素人 vs 专家**：Tab 标签只给名字，业务差异（输出格式、采集维度、数据独立）用户得自己猜
   - 建议：Tab 副标题一句话区分

3. **AI 等待时间**："预计需要数分钟"模糊到无意义；真实 API 下响应差异 10s-90s
   - 建议：`estimatedSec = 20 + accounts.length * 6` + 已耗时显示

**确认的改进方案（10 新发现 + 2 架构债务）：**

#### Batch 1 · 安全阻塞（0.5-1 天）
- P0-V4-1：API Key 迁后端 BFF（方案同 v3，必须本轮动手）

#### Batch 2 · 降学习成本 + 对齐文案（1.5 天）
- P1-V4-1：上传 Popover 三按钮（下载插件 / 教程 / 示例数据）
- P1-V4-2：`confirmRegenerate` 加 `setFavoritePersonaIndex(null)` —— Dialog 文案说"首选会丢失"但代码没清，真实 Bug
- P1-V4-3：partialize 对 `accounts` sanitize，剥离 `blob:` 开头的 URL（v3 方案 C）—— v3 只解决了"内存泄漏"，没解决"持久化失效数据"
- P1-V4-4：`callClaude` 按 status 映射中文错误（429/5xx/401）；错误态加"您的 N 个账号已保留"安抚文案
- P1-V4-5：Tab 下方加副标题区分素人/专家

#### Batch 3 · 异常流与一致性（0.8 天）
- P2-V4-1：ZIP 大小限制（>50MB 警告 / >200MB 拒绝）
- P2-V4-2：ZIP 失败结构化错误码 + 定性修复提示
- P2-V4-3：动态估时 + 已耗时
- P2-V4-4（6 小项）：Cmd+Enter UI 提示 / 卡片展开 chevron / 编辑按钮常驻 / 删除色 rose-600 统一 / PersonaPromptDialog 随 activeType 聚焦 / 导出文件名加 HHmm

#### Batch 4 · 死代码清理（0.3 天）
- A6：删 `analyzeUserProfiles` 死函数（`xhs-studio.ts:294-315`，22 行无调用方）
- A7：`AccountSource` 类型收敛到 `'upload'` —— 实际只用一值，`plugin` 已下线、`manual` 无入口

**实施总计：** 2.6-3.1 天 · 4 批

**v3 → v4 修复率：** 10/12 = 83%（P0-V3-1 未修 + A3 延期）。连续两轮 88% → 83%，团队执行力持续高位。

**文档位置：** `docs/superpowers/reviews/2026-04-21-xhs-ip-persona-management-v4.md`

### 小红书 IP 人设管理 - 第五轮审查决策 (2026-04-21 v5)

**背景：** v4 审查后当日团队即动手修，工作区 20+ 文件未提交改动。v5 审查核对 v4 的 13 项基线（10 新 + 1 v2 遗留 + 2 架构债务），并针对 v4 后的两大动作复盘：(1) P0-V4-1 API Key 迁 BFF 代理（新增 `app/api/ai/chat/route.ts`）；(2) 布局从左右分栏改单页栈式 + 砍 favorite 标星功能。

**最紧急结论：**

- **🚨 P0-V5-1（继承演进）：BFF 代理留了 `DEMO_FALLBACK_KEY` 硬编码 + 缺启动守卫**
  - 位置：`apps/web-engine/src/app/api/ai/chat/route.ts:22-23,30`
  - `const DEMO_FALLBACK_KEY = 'sk-poe-UBuy5jOf...'` 明文在服务端文件；`const apiKey = process.env.POE_API_KEY ?? DEMO_FALLBACK_KEY` 无条件降级
  - 教训：v3 用"加注释代替修复"，v4 升级成"加 BFF + 留 fallback"，**模式一样** —— 把责任推给"未来的上线时"。v5 原则："代码里只要有可被执行路径引用到暴露 Key 的字面量，问题就没关闭"
  - 同时伴随 **P0-V5-2**：`/api/ai/chat` 完全无鉴权（middleware.ts 显式排除 `/api`），匿名 AI 账单打印机

**BFF 生产安全最小集（A8 架构债务）清单：**
1. 鉴权（P0-V5-2）
2. Rate limit + prompt size cap（P1-V5-1）
3. Prompt size cap（P1-V5-1）
4. 环境变量启动守卫（P0-V5-1）
5. console.log 生产守卫 + 错误文案 humanize（P1-V5-2）
6. max_tokens / thinking.budget_tokens 硬编码（P1-V5-1 后半）
7. request ID / trace（可延期）
**上线最小集：1+2+3+4+5 必须全做；6+7 可延期**

**布局重构副作用（产品侧回退）：**

- **P1-V5-3：`analysis-output-panel.tsx` 空状态被完全删除** —— 老版本"等待 AI 生成 / 点击左栏「开始 AI 分析」"引导消失；虽然 `ImportProgressBar` 里"合计 N/MIN-MAX + 已达标"还在，但**行动引导**没有新位置承接
- **P1-V5-4：favorite 标星功能被砍（激进方案 B，不是建议的方案 A）** —— v4 P1-V4-2 建议是"`confirmRegenerate` 里加 `setFavoritePersonaIndex(null)`"，实际实施改为"整个功能砍掉"。产品决策疑问 —— **砍是临时规避还是定位调整？等 PM/用户确认**
- **学习成本三门槛新增门槛 ④ 采集完成后下一步 / ⑤ 5 套方案如何收敛** 均从绿色退回黄色

**确认的改进方案（9 新发现 + 1 架构债务 A8）：**

#### Batch 1 · 安全阻塞（1-1.5 天）
- P0-V5-1：删 `DEMO_FALLBACK_KEY` + 启动环境守卫（若缺 env 立即 throw）
- P0-V5-2：`/api/ai/chat` 加鉴权（最低"共享密钥"头，长线迁 `@lnct/api` 主鉴权）
- P1-V5-1：rate limit（per-IP 5 req/min 起步）+ prompt size cap（200K 字符 / ~50K tokens）
- 同步动作：Poe 控制台吊销 `sk-poe-UBuy5jOf...`（两轮审查报告 + git 历史三重暴露），新 Key 只通过 env 注入

#### Batch 2 · 产品决策（0.3 天 + 确认等待）
- P1-V5-4：favorite 功能去留 —— 先 PM/用户确认，建议回滚到方案 A（清零而非删功能）

#### Batch 3 · 体验回补（0.5-1 天）
- P1-V5-3：补回"采集完成后下一步"引导（方案 A：ReferenceWorkspace 底部提示行 `canAnalyze && "点击右上角「开始 AI 分析」→"`）
- P2-V5-1：PersonaCard `min-height` 稳定 sticky 底栏（避免切方案视觉跳跃）
- P2-V5-2：折叠双入口合并（展开态 chevron 按钮替代独立"折叠"按钮）

#### Batch 4 · 清理与细节（0.5 天）
- P1-V5-2：BFF 5 处 `console.*` 加 `NODE_ENV` 守卫；错误文案 humanize 不透传原文
- P2-V5-3：错误分流改用 code 而非 `error.includes('繁忙')` 字符串匹配
- A8 延期项：BFF `max_tokens` 可配置、request ID

**实施总计：** 2.3-3.3 天 · 4 批（不含 Batch 2 产品决策等待）

**v4 → v5 修复率：** 12/13 = 92%（A3 继承延期）。连续三轮 88% → 83% → 92%，执行力从高位小幅波动后回到最高档；这次能达 92% 是因为 v4 审查同日就动手修。

**产品决策回顾（未在 v4 前置 spec 的两次激进动作）：**
1. **砍 favorite 功能** —— v4 P1-V4-2 方案 A/B 建议推荐 A，实施走 B 激进版。**教训：审查建议 B 作为备选，实施方选激进版也 OK，但必须在 PR description 或 v5 前置 spec 里留痕，否则下轮审查要专门回探"为什么这么做"**
2. **布局栈式重构** —— v4 审查压根没讨论布局重构，这是 v4 → v5 期间团队独立决策。重构方向合理（节约垂直空间、大屏更聚焦），但没扫所有上游反馈点（空状态引导、人设卡 sticky 容器）

**文档位置：** `docs/superpowers/reviews/2026-04-21-xhs-ip-persona-management-v5.md`

### 选题调研（topic-research）- 首轮审查决策 (2026-04-21 v1)

**背景：** 选题调研模块近两周密集开发（20+ commits），尚未经过产品审查。首轮无基线，从产品体验 + 架构双角度全覆盖。30 文件 / 4288 行，最大 store 557 行未撞 800 墙。

**最紧急结论（Batch 1 上线阻塞）：**

- **🚨 P0-T1-1：Stream 恢复后不解析结果写回 store**
  - 位置：`apps/web-engine/src/app/[locale]/topic-research/hooks/use-topic-stream-resumption.ts:33-49`
  - `useAiGenerate({ slugId })` 未传 `onComplete`，恢复成功后仅调 `finalizeBoundStep('completed')` 把 status 置为 completed，但 `setStep2AnalysisResult` / `setStep3Data` 未被调用
  - 结果：用户刷新页面 → step2 显示"AI 深度分析洞察"但三列标签全空 + "生成选题"按钮永久 disabled；step3 同理
  - 修复：把 `parseStep2Result` / `parseStep3Result` 从原 hook 导出，在 resumption hook 里也传一份 onComplete

- **🚨 P0-T1-2：Chrome 插件下载 URL 完全未配置 = 新用户 0→1 激活漏斗断裂**
  - 位置：`components/topic-research-empty.tsx:102-110`（未传 downloadUrl 给 `ChromePluginCard` 和 `InstallGuideModal`）+ `chrome-plugin-card.tsx:55-61`（空 onClick）+ `install-guide-modal.tsx:51-57`（仅 console.warn）
  - 现象：新用户点「下载插件」按钮无任何反应，点教程里「点击下载 zip 文件」也只 log 到 console
  - **这是 xhs-ip v5 lessons「学习成本三门槛之门槛 ① ZIP 从哪来」的完全重演** —— topic-research 在 v1 就没吸收这个经验

**学习成本三门槛对齐（复用 v5 框架）：**

| 门槛 | 状态 |
|---|---|
| ① 插件从哪来 | 🔴 P0-T1-2 |
| ② 上传后怎样算有效 | 🟡 缺"加载示例数据"入口 |
| ③ AI 等待时间 | 🟡 AiLoading 无预计时长 + 已耗时（对标 v4 P2-V4-3） |
| ④ 分析完如何校对 | 🟢 AnalysisBanner 配色 + 计数 OK |
| ⑤ 方案如何收敛 | N/A（只生成 1 套 topicDirections） |
| ⑥ 插件推新数据感知 | 🟢 Banner + Prompt 覆盖完整 |

**xhs-ip 已知反模式的跨模块重演（3 条）：**

1. **错误分类器字符串匹配** —— v5 P2-V5-3 决策要求改 code 而非 `includes('繁忙')`，但 `use-ai-generate.ts:70-87` 仍用 `lower.includes('429' / 'timeout' / '限流')`
2. **console.error 无 NODE_ENV 守卫** —— v5 P1-V5-2 决策，本模块至少 5 处（step2/step3 analyze hooks、SSE hook、API service、install-guide-modal）
3. **Blob/临时凭证持久化无 sanitize** —— 本模块无 Blob，但 `store:483-489` persist 无 partialize，`loading + sessionId` 会持久化；若 SSE 意外断连 UI 无 onError 触发，下次打开会无限 resume 失效 sessionId

**新发现的架构问题（3 条）：**

1. **P1-T1-3 组件卸载时 abort → status='error' + sessionId 被清**
   - `use-ai-generate.ts:259-264` cleanup 触发 abort → `finalizeError` → 清 sessionId + 写 error 态
   - 用户在 step2 loading 期间路由跳走再回来，`useTopicStreamResumption` 因 sessionId 被清无法恢复
   - Next.js 16 cacheComponents 当前缓解但不根治
2. **A1 store 557 行逼近 800 墙** —— 已有 4 个 action group 但在同一文件，建议按 xhs-ip v1 lessons.md:51-58 切片模式拆成独立 slice 文件
3. **A3 `createTopicResearchTask` 无幂等保护** —— 首次失败后重试会产生多个 taskId 记录（若后端非幂等）

**代码质量硬约束：**
- ✅ 文件 ≤800、函数 ≤100、Props ≤10（最大 9）、无循环依赖、无 any、无 @ts-ignore
- 🔴 **测试覆盖率完全为 0** —— 违反 CLAUDE.md ≥60%；最该补的 pure function：parseXhsJson/Md/Txt、parseBatchAdded、capBatchByTotalComments、hash32、extractJsonPayload、classifyStreamError

**确认的改进方案（2 P0 + 5 P1 + 8 P2 + 3 架构债务）：**

#### Batch 1 · 核心断裂修复（1-1.5 天，上线阻塞）
- P0-T1-1：resumption hook 传 onComplete 解析 step2/step3 结果 + 调 setStep2AnalysisResult/setStep3Data
- P0-T1-2：配置插件 ZIP URL + TopicResearchEmpty 传 downloadUrl + 按钮 loading/toast 反馈 + 建议加"加载示例数据"

#### Batch 2 · 稳定性（0.8 天）
- P1-T1-2：persist partialize + sessionId/loading 启动时 sanitize
- P1-T1-3：cleanup 不清 sessionId/不写 error；abort 区分主动中断 vs 组件卸载
- P1-T1-5：封装 `@/lib/utils/log.ts` 的 logError + 5 处替换

#### Batch 3 · 质量回补（1 天）
- P1-T1-1：错误分类改 code（需推 useStreamChat 透传 status/code）
- P1-T1-4：`TopicDirection.keywordsUsed / demandStage` 死字段 —— 需 PM 对齐：展示（推荐）还是删除
- P2-T1-1/2/6/7：parseXhsJson 字段容错 · hash32 加 length 维度 · suggested_topics 空错误文案分流 · dropdownKeywords 超 10 条截断

#### Batch 4 · 架构债务 + 测试（1-1.5 天）
- A1：store 按 4 group 切独立 slice 文件
- A2：partialize 工具函数沉淀到 @/lib/stores/utils
- 补 parse-xhs-json.test.ts / parse-xhs-md.test.ts / parse-xhs-txt.test.ts / store-cap.test.ts

**实施总计：** 3.8-4.8 天 · 4 批

**产品优化机会（非紧急）：**
- AiLoading 加动态估时 `20 + N * 6s` + 已耗时（v4 P2-V4-3 对齐）
- step3 生成后加"加入收藏/一键导出 MD"承接动作
- 上传拖拽 + 进度反馈（大 JSON 解析同步会 UI 假死）
- keywords > 50 时提示"过多可能稀释分析"
- NoteRow 超 50 条硬截断改为"已隐藏 N 条，展开全部"

**文档位置：** `docs/superpowers/reviews/2026-04-21-topic-research-v1.md`

**下轮（v2）审查聚焦：** Batch 1 P0 是否真正关闭 · v4 P2-V4-3 动态估时是否回补 · 字符串匹配错误分类是否改 code · persist partialize 是否正确 sanitize loading 态

### 选题调研（topic-research）- 测试用例对齐补充审查 (2026-04-21 v1+TC)

**背景：** v1 首轮审查完成后，收到 QA 提供的 126 条测试用例（XHS_Helper 插件测试用例表，TC001-TC126），逐条对照 web 端代码，暴露出 15 条首轮未发现的 gap（其中 2 条 P0 核心规则错误）。

**最紧急结论（在原有 P0-T1-1/T1-2 之外）：**

- **🚨 P0-T1-3 · TC096/TC097 · 无搜索词时按钮禁用但 step1Alert 无提示**
  - 位置：`page.tsx:160-175` step1Alert 只检查 `comments.length`，无 keywords 分支；`use-topic-action-button.ts:41-42` meetsCondition 同时检查 comments 和 keywords
  - 结果：用户只导入评论无搜索词 → 按钮置灰 + 完全无提示 → 用户不知为何禁用
  - 修复：step1Alert 优先级 `评论不足 → 搜索词缺失 → 评论已达上限`

- **🚨 P0-T1-4 · TC115/TC116/TC117 · step2→step3 三档阈值规则完全错配**
  - TC 要求 3 档：`<3 红色阻止 / 3~4 黄色警告可生成 / ≥5 绿色正常`
  - 代码现状：`MIN_STEP2_COUNT=3` 同时承担"可生成下限"和"警告边界"两职能，造成 **count=4 时显示绿色**（应黄色），**count<3 时无红色提示**（只是置灰）
  - 根因：单阈值承担两个语义 → 应拆为 `MIN_STEP2_GENERATE=3` + `MIN_STEP2_HEALTHY=5`
  - AnalysisBanner 需补红色分支（< MIN_STEP2_GENERATE 时）

**P1 级新发现（10 条）：**

| ID | TC | 问题 | 修复位置 |
|---|---|---|---|
| P1-T1-6 | TC068/TC071 | 非法格式静默丢弃 + 多失败弹窗只弹第一个 | page.tsx handleFileChange + parseFailedFile 单值 → 数组化 |
| P1-T1-7 | TC076 | 概览栏笔记数未 cap 50（列表截断但 stats 没截断） | applyToTopicResearchStore 加 notes cap |
| P1-T1-8 | TC079 | 追加新数据后无"分析过期"提示 | store 加 step2.isStale + UI banner |
| P1-T1-9 | TC082 | 笔记 = 3 时应禁止删除（类比 step2 标签 MIN=3） | NoteRow onDelete guard |
| P1-T1-10 | TC090/TC091 | 插件推送自动导入无 Toast 提示数量 | useBatchAddedSse atStep1 分支加 toast |
| P1-T1-11 | TC092 | AI 分析中收到推送前端无任何反馈 | enqueue 时若在页面 + step>=2 触发 throttled toast |
| P1-T1-12 | TC101 | 429 限流不自动重试（TC 要求 5s/3 次） | finalizeError 检测 rateLimit 触发 setTimeout 重试 |
| P1-T1-13 | TC114 | **下拉词与三类标签匹配的排前 + 紫色高亮 + N/M 未实现** | 新增 matchKeywords 工具 + TagColumn highlightIds |
| P1-T1-14 | TC117 | "每类至少 3 个标签才可生成"红色提示未实现 | 合并 P0-T1-4 |
| P1-T1-15 | TC119 | 选题生成最多 20 条未硬限制 | parseStep3Result .slice(0, 20) |

**P2 级新发现（3 条）：**

- P2-T1-9 · TC072 · 同文件二次上传应"更新"而非"跳过"（addNotes 是 dedupe 跳过，不是 upsert）
- P2-T1-10 · TC078 · 追加数据应**排在老数据上方**（一行修复：`[...deduped, ...state.notes]`）
- P2-T1-11 · TC108 · 标签按频次从高到低排序（需 Agent prompt 对齐返回 frequency）

**产品新功能（非 bug，需 PM 对齐）：**

- **P1-T1-13 下拉词匹配高亮** 是核心产品功能 —— 把评论分析洞察（痛点/梦幻/情感）与用户真实搜索行为（下拉词）做交叉验证的关键 UI；TC114 明确要求但 v1 代码完全未实现。**建议本轮 Batch 3 内完成**，否则要在"已知缺陷"里登记

**修复批次调整（v1 从 3.8-4.8 天 → 6.3-7.8 天）：**

- Batch 1 阻塞：+P0-T1-3 + P0-T1-4（+0.5 天）
- Batch 2 稳定性：+P1-T1-6/10/11/12（+0.8 天）
- Batch 3 质量回补：+P1-T1-7/8/9/13/15 + P2-T1-9/10/11（+1.2 天）
- Batch 4 架构债务不变

**跨项目洞察：**

- **审查报告要跑 QA 测试用例对齐** —— v1 首轮七段式覆盖了产品体验 / 架构 / 硬约束，但"规则是否按 PRD 正确实现"必须靠 QA 用例逐条对齐；15 条 gap 全在 v1 扫过的代码文件里，但没对 PRD 就看不出来
- **单阈值多语义是常见反模式** —— MIN_STEP2_COUNT=3 同时管"禁用下限"和"警告边界"，TC115-117 一对齐立刻暴露
- **产品功能"解析落库但 UI 不渲染" = 死字段重演** —— 下拉词镜像到 store 但 UI 无匹配逻辑，类似 v1 P1-T1-4 keywordsUsed/demandStage 死字段；只是这次是**还需要补 UI**，不是"删字段"

**文档位置：** `docs/superpowers/reviews/2026-04-21-topic-research-v1.md`（第八章）

**下轮（v2）审查聚焦：** 所有 P0 是否关闭 · TC115-117 三档阈值规则落地 · TC114 下拉词匹配高亮是否实现（或是否在缺陷清单登记）· TC101 自动重试是否在错误 code 分类前/后做

### 我的内容（my-content）- 首轮审查决策 (2026-04-24 v1)

**背景：** `demo/product-demo` 分支新建 my-content 模块（19 文件 / ~4524 行），作为"一次采集多处引用"的中枢。首轮无基线，按 PRD `docs/prd/my-content-hub.md` 做"计划 vs 实际"对齐扫描。

**最紧急结论（Batch 1-3 阻塞）：**

- **🚨 P0-M1-1~P0-M1-2 · PRD 范围边界 4 项重大偏离，零留痕**
  - §2 "老分组「我的资产」完全不动" → 实施把 `my-collection` + `materials` 加入 `hiddenMenuItems`（MainLayout.tsx:86-92）
  - §7 "用户文件夹 / 标签 —— 仅用自动分组" → 实施做了完整 folder CRUD（4 个 action + 7 类 folderId + 树形 UI）
  - §4 "4+3=7 类 Tab" → 实施 10+2=12 类（新增笔记列表/标题/正文 + AI 产出 2 类）
  - §3 "新增分组 + 两菜单" → 实施合并到老分组 + 单菜单
  - **模式升级：** xhs-ip v5 lessons "产品决策的激进执行要留 PR description 或前置 spec 痕迹" 首次用在 "PRD 明确说不做"场景 —— 更严重的是"扩大范围而非缩小"，代表实施团队在开发时主动突破 PRD 而非回退，没留任何动机解释

- **🚨 P0-M1-6 · 引用跳转下游不 toast = Demo 核心价值缺失**
  - PRD §10 验收第 5 条："跳转后目标页 toast 显示收到数据" —— 这是整个 Demo 证明"一次采集多处引用"架构愿景的核心演示点，却没实施
  - 9 个下游页面（xhs-ip/xhs-studio/xhs-research/note-optimization/viral-clone/live-photo/ai-design/batch-replace/note-agent）全部不识别 `?ref_source=my-content&ref_type=&ref_ids=`
  - **推荐修复方案：** 在 `layout.tsx` 加 `useRefParamToast()` 全局 hook，一次接入全部，不用改 9 个下游页面

**硬约束违反（CI 会拒）：**

1. `mock/fixtures.ts` 1238 行超 800 墙
2. `CategoryNode` 136 行 / `AccountDetailDialog` 109 行 / `NoteDetailDialog` 105 行 超 100 墙
3. 10+ 处 `biome-ignore lint/complexity/noExcessiveCognitiveComplexity` 靠注释绕过复杂度约束
4. 测试覆盖率 0%（违反 CLAUDE.md ≥60%）

**PM 决策二选一（v2 前必须做）：**

- **方案 A · 回退对齐 PRD**（1-1.5 天）
  - 删除 folder CRUD + 类型字段
  - 恢复老菜单不隐藏
  - 删除 AI 产出 2 类（或移到独立页面）
  - CategoryTree 改纯分类列表
- **方案 B · 修订 PRD 并留痕**（2-3 小时）
  - v2 前置 spec 文件 `docs/prd/my-content-hub-v2.md` 解释每项偏离动机
  - PRD §7 "不做"清单 4 项改为"支持"
  - git commit message 或 PR description 追补留痕
  - **默认推荐 B**（因为实施质量不差 + 方案 A 工作量大 + 12 类结构更贴合后续使用）

**修复批次：** 5-6 天 · 6 批

- Batch 1（CI 阻塞，1 天）：拆 fixtures + 拆三个超 100 行函数
- Batch 2（PM 决策，0.5-2 天）：PRD 对齐或修订
- Batch 3（Demo 价值，1 天）：ref 参数 toast 全局 hook + 入库动画 + 死按钮/confirm/批量删除确认
- Batch 4（学习成本，1 天）：EmptyState 三按钮 + 上传文案 + 批量选择全局感知 + clearAll 后按钮失效修复
- Batch 5（架构债务 + 测试回补，1-1.5 天）：fixtures 拆文件 + migrate + 抽 EmptyState/format + deleteFolder 优化 + PrimaryTab + 单元测试
- Batch 6（P2 打磨，0.5 天）

**文档位置：** `docs/superpowers/reviews/2026-04-24-my-content-v1.md`

**反模式跨模块复用统计（my-content v1）：**

| 反模式 | 首次出现 | 复用记录 |
|---|---|---|
| 学习成本门槛 ① 插件从哪来 | xhs-ip v4 P1-V4-1 | topic-research v1 P0-T1-2 · my-content v1 P1-M1-1（**第 3 次**） |
| 死按钮（空 onClick） | topic-research v1 P0-T1-2 | my-content v1 P1-M1-2 + P0-M1-5（**第 2 次**） |
| 死字段（类型定义但 UI 不用） | topic-research v1 P1-T1-4 | my-content v1 A5（PrimaryTab）（**第 2 次**） |
| PRD 激进执行无留痕 | xhs-ip v5 | my-content v1 **4 项并发**（**升级**） |

**下轮（v2）审查聚焦：**
- Batch 2 PM 决策是否留痕
- 学习成本门槛 ① 是否第 4 次重演（若是 → 升级为 lint rule）
- 测试覆盖率是否从 0% 提到 30%+
- version=4 → 5 migrate 是否在用户刷新后无感
- 引用链路 toast 是否在全部 9 个下游页面生效

### 我的内容（my-content）- 第二轮审查决策 (2026-04-24 v2)

**背景：** 用户反馈"还是个半成品"，v2 聚焦「数据结构目录 / 布局 / UI / 交互 / 展示」。v1 的 14 条 P0/P1 中 11 条已修（79%），P0 全闭环（含 useRefParamToast 全局 hook + fixtures 拆分 + PRD v2 前置 spec 追认）。

**最紧急结论（v2 P0 三条）：**

- **P0-M2-1 · 左右栏冗余 + 三层导航嵌套** —— 点"整篇笔记" root → 右栏 FolderBrowser（文件夹卡片） → 再点一次才到 NotesTab；左栏 CategoryNode 展开同样能进文件夹，两条路径重叠
  - 方案 A（推荐）：FolderBrowser 降级为"文件夹管理页"（右上角按钮进入），默认右栏直接显示全部数据
  - 方案 B：删除 FolderBrowser，全靠左栏做文件夹导航

- **P0-M2-2 · treeSel 是 useState · 无 URL 同步** —— 刷新回默认 / 链接不可分享 / 浏览器后退失效；与 xhs-ip / topic-research 的成熟模块对比，URL 同步是"模块成熟度"的硬指标

- **P0-M2-3 · 筛选能力全面缺失** —— 10 个 tab **全部没有时间范围筛选**（PRD §4.2 硬要求），notes 缺账号筛选，accounts 缺 IP 属地筛选；"按上周找资产"、"按账号找笔记"完全无法执行，mock 数据量小没暴露但架构上已废

**"半成品感"五大结构性根因：**

1. **导航栈三层嵌套 + 左右栏冗余**（根因一 · 最强感知，第一眼就懵）
2. **12 类实体横向平铺无主次**（根因二 · 笔记/笔记列表/标题/正文本质都是笔记切片却平级）—— "原材料 / AI 产出" 是**来源视角**而非**使用视角**，与用户心智不符
3. **筛选能力全面缺失**（根因三 · PRD §4.2 硬性要求，9/10 tab 不满足）
4. **跨分类关联导航完全断裂**（根因四 · 数据侧关联齐全，UI 侧零承接）—— 笔记→账号 / 标题→源笔记 / 评论→笔记 / 下拉词→搜索词 全不跳
5. **文件夹功能形同虚设**（根因五 · store 有 moveToFolder action · UI 无批量入口 · 无重命名入口 · 无拖拽 · 展开不持久）

**修复总成本：** 3-4 天消除"半成品感"最小集（Batch 1 v1 遗留清零 + Batch 2 左右栏合并/URL 同步 + Batch 3 筛选补全）

**修复分批：** 6-8 天 · 6 批

- Batch 1（v1 遗留快速赢，0.5-0.8 天）：上传死入口 + 展开持久 + 全选按钮
- Batch 2（半成品感清除，1.5-2 天）：左右栏合并 + URL 同步 + EmptyState 激活
- Batch 3（PRD §4.2 对齐，1-1.5 天）：时间范围 + 账号 + IP + 爆款排序 4 项筛选
- Batch 4（关联 + 文件夹闭环，1.5-2 天）：跨分类跳转 + 批量移入 + 重命名 + Sheet 详情
- Batch 5（架构债务 + 测试，1-1.5 天）：UI slice + 计数 hook + folder 过滤工具 + 测试 0→30%+
- Batch 6（P2 打磨，0.5 天）

**v1 未修项的共同特点：** 全选按钮（10 分钟）、URL 同步（1 小时）、上传死入口（要么做 mock 要么删按钮）—— 都是"小改动但用户路径断裂"类型，不做就持续暴露

**架构新债务（A7-A9）：**
- A7：UI 状态散布 3 处（treeSel/expanded/selection 各自 useState），无统一 UI slice
- A8：FolderBrowser 与 CategoryTree 各实现一套计数逻辑，DRY 违反
- A9：10 个 tab 各自复制粘贴 folderId 过滤的三行代码

**文档位置：** `docs/superpowers/reviews/2026-04-24-my-content-v2.md`

**下轮（v3）审查聚焦：**
- Batch 2 能否真正消除"半成品感"（左右栏合并后用户点"整篇笔记"是否 1 次到位）
- Batch 3 筛选完整度（PRD §4.2 对 10 tab 做交叉表格）
- "AI 产出"分组是否改名为"我的收藏"（根因二 · 若没改升级为决策强制）
- 测试覆盖率从 0% 进到多少（连续三轮不补将升级为机制性阻塞）

---
*最后更新：2026-04-24（my-content v2）*
