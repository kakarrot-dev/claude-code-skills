# lnct-web 项目经验教训

> 此文件记录项目中遇到的问题和解决方案，避免重复踩坑。

## 避免的坑
<!-- 记录遇到的问题和避免方法 -->

### 小红书爆款复刻工具审查发现的问题 (2026-02-11)

**反馈机制不足：**
- ❌ 问题：图片生成失败只显示"加载失败"，无具体原因，用户不知道如何解决
- ✅ 避免：失败状态必须显示明确原因（超时/违规/模糊），提供重试入口

**进度不可见：**
- ❌ 问题：3-5分钟等待无进度提示，用户焦虑，容易中途放弃
- ✅ 避免：长时操作（>30秒）必须显示进度条和预计时间

**错误状态清除不及时：**
- ❌ 问题：解析失败后输入框保持红色，需要用户重新输入才能恢复
- ✅ 避免：错误状态应在用户开始修正时立即清除，不要等到操作完成

**重试流程割裂：**
- ❌ 问题：失败弹窗只有"确认"，关闭后需要手动再点一次操作按钮
- ✅ 避免：失败弹窗提供"重试"按钮，一键重试，不要让用户重复操作

**移动端交互遗漏：**
- ❌ 问题：删除按钮 hover 显示，移动端无法 hover，无法删除图片
- ✅ 避免：重要操作在移动端必须常驻显示，不能依赖 hover

## 成功的实践
<!-- 记录验证有效的做法 -->

### 产品审查最佳实践 (2026-02-11)

**问题分级有效：**
- P0/P1/P2 分级明确，优先级清晰
- P0 立即修复，P1 优先处理，P2 迭代优化
- 用户可以根据资源情况选择处理哪些问题

**逐个确认方案：**
- 每个问题提供 2-3 个方案选项，让用户选择
- 不擅自决策，避免返工
- P2 问题可以批量确认，提高效率

**设计文档分层：**
- P0 详细设计（布局图 + 视觉规范 + 交互说明）
- P1 简化设计（关键视觉 + 核心样式）
- P2 设计原则（实现方式 + 验收清单）
- 根据优先级决定设计详细度，平衡质量和效率

### Code Review 限制必须提前规划 (2026-04-20)

**800 行单文件 / 100 行单函数的 pre-commit hook 是"最后一道墙"，一旦撞上必返工拆文件：**

- ❌ 坑：xhs-ip 二轮修复时 `stores/xhs-studio.ts` 新增 startAnalysis/cancelAnalysis 等 action 后达 829 行，`mock/ip-project.ts` 加推送模板达 862 行，`createPersonaGeneratorSlice` 函数 190 行全部触红
- ✅ 避免：写 spec 时就要拆模块 —— 原子切片独立文件（如 `persona-generator-slice.ts`），大 mock 数据独立文件（如 `push-templates.ts`），函数内用 `makeSyncActions` / `makeAsyncActions` 等 factory 拆分 closures
- **经验数字**：zustand slice 超过 6 个 action + 异步逻辑就应该拆独立文件，不要堆在主 store 文件里

### 多 Agent 协同的沙箱权限陷阱 (2026-04-20)

**`.claude/settings.local.json` 的 Bash 权限是按目录前缀授权，目录不同权限独立：**

- ❌ 坑：Teammate C 要 `rm xhs-ip/components/*.tsx` 被沙箱拒绝，因为只授权过 `xhs-studio/` 前缀，它退路选择了把文件写成 `export {}` stub（脏数据）
- ✅ 避免：Lead 派发含文件操作的任务前，先跑一个 dry-run 命令测权限；或在 prompt 里明确"如权限被拒，直接放弃并报告，不要 stub"
- **补救**：Lead 动手做 rm 是合理的（沙箱权限是环境问题，非业务决策）

### Agent 缺少 TaskUpdate 工具时的回补 (2026-04-20)

**subagents 被派 general-purpose 类型时默认不带 Task 工具集，只能靠 Lead 在通知回来时补状态：**

- ❌ 坑：Teammate A/B/C 都报告"TaskUpdate 工具不可用，请 Lead 代为同步"
- ✅ 避免：给 subagent 的 prompt 开头写"TaskUpdate 工具如不可用请跳过，状态由 Lead 在 task-notification 后补"，避免 agent 卡住浪费 tokens

### Agent 发现必须交叉验证，不能直接采纳 (2026-04-20)

**并行派 Explore agent 做审查时，agent 的结论有 20-30% 的误判率，PM 必须亲自核对：**

- ❌ 坑：v3 审查时 Agent A 说"A1 dead code 未修"，但我 `find` 验证 5 个文件全部已删；Agent B 说"mock API 没有容错逻辑"，但 `xhs-studio.ts:366-368` 早就接入真实 API + 有 fallback；Agent B 把 blob URL 泄漏评 P0，实测单次 <20MB，应降 P1
- ✅ 避免：agent 报告只作线索，**每个"已修/未修"结论必须 Lead 亲自 `find` / grep 验证；每个 P0/P1 评级必须 Lead 验实际影响量级再定档**
- **产出质量：** Lead 交叉验证时常能额外挖出 agent 漏掉的问题（v3 里 API_KEY 前端硬编码、ReferenceToolbar Props 超限都是 Lead 补的）

### 审查报告要核对上轮基线再说新发现 (2026-04-20)

**基线对比是"审查可信度"的第一道验证，user-preferences.md 明确要求：**

- ❌ 坑：如果一上来就挖新问题，会遗漏"上轮 P0 是否已解"的核心信息；读者无法快速判断迭代进度
- ✅ 避免：审查报告固定用"一、基线对比 → 二、新发现 → 三、产品总结 → 四、架构总结 → 五、批次 → 六、硬约束 → 七、优化机会"七段结构
- **经验数字：** 上轮 17 项的修复率 88%（v2→v3 跨 ZIP 重构 + 真实 API 接入）说明团队执行力强，这个数据本身就值得在总览里放第一行

### "加注释代替修复"不是关闭问题 (2026-04-21)

**审查时要看"根因是否被消除"，不是"开发者有没有意识到问题"：**

- ❌ 坑：v3 标记 P0-V3-1 的 API Key 硬编码；v3→v4 期间开发者加了 12 行 `⚠️ 安全警告 · TODO(后续必改)` 注释 + 引用审查报告路径，但 Key 本身完全没动，还在 bundle 里
- ✅ 避免：验证 v3 已修项时不要只看 commit message 或代码周围的注释；必须 grep 实际代码还是不是原样
- **判定原则：** 如果一个问题"是否被修"只能靠注释来体现，那它就是没被修

### Blob URL 生命周期必须一次扫"运行期 + 持久化"两个场景 (2026-04-21)

**v3 解决了 Blob URL 的运行期内存泄漏，但没解决持久化场景下的失效：**

- ❌ 坑：v3 P1-V3-1 把 `revokeAccountBlobs` 加到 `removeAccount / removeAccounts / clearAccounts / resetGenerator` 四个 action 里，完美闭环运行期。但 zustand persist middleware 的 partialize 完整保留了 `avatarUrl` / `posts[].coverUrl`，这些 `blob:http://...` 字符串跨 session 必失效 → 用户刷新页面头像断图
- ✅ 避免：凡是持久化 + 含 blob URL / ObjectURL / DataURL 的场景，partialize 必须 sanitize 或改存 path → IndexedDB 映射
- **扫两个场景的清单：** （1）运行期内存 `URL.revokeObjectURL`；（2）持久化时剥离或替换；别只做一半

### "三值类型只用一值"是演进路径上的常见死代码 (2026-04-21)

**v3 演进时（插件 → ZIP）只改了 writer，reader/type 没跟着收敛：**

- ❌ 坑：`AccountSource = 'plugin' | 'upload' | 'manual'`；v3 插件推送下线后 writer 只写 `'upload'`，但 type 三值依然在，`account-table.tsx` 的 SOURCE_CONFIG 还有 3 套 Badge 配色 —— UI 占位 + 类型表达失真
- ✅ 避免：架构演进时除了改 writer，还要问"reader 端有没有死分支"、"类型定义有没有收敛"、"UI 配置有没有遗留"
- **Grep 模式：** 找出某个 enum 值在 writer 端的全部引用，如果只剩一个值，type 就应收敛

### 执行力数据要放总览第一行 (2026-04-21)

**83% 的修复率本身就是产出洞察：**

- ❌ 坑：如果把修复率藏在基线对比表的结论行，读者要扫完 12 行才知道"团队做得怎么样"
- ✅ 避免：总览表的第一行固定写 "上轮 N 项基线修复率"；修复率数字是团队执行力的量化信号，连续三轮 88% → 83% → 92% 证明稳定在高位，可以信任后续承诺的交付周期

### BFF 迁移的"最小必要"不能等到"上线前"（2026-04-21 · v5）

**v4 建议"API Key 迁后端 BFF"是对的，但 v5 发现实施只做了"Key 不进客户端"这一层，鉴权/限流/fallback 删除/日志守卫全缺 —— 生产就绪度只有 45%：**

- ❌ 坑：`apps/web-engine/src/app/api/ai/chat/route.ts:22-23` 硬编码 `DEMO_FALLBACK_KEY` + `process.env.POE_API_KEY ?? DEMO_FALLBACK_KEY` 无条件降级；`/api/ai/chat` 无任何鉴权，`middleware.ts` 还显式排除 `/api/**`；5 处 `console.*` 无 `NODE_ENV` 守卫；错误原文透传前端
- ✅ 避免：BFF 代理的"生产安全最小集"有 5 条硬要求 —— 鉴权 / rate limit / prompt size cap / 环境变量启动守卫 / console 生产守卫。任何一条没做就不能让代码暴露到**非一次性本地演示**之外的任何场景
- **审查原则升级**：过去只看"Key 是否打进客户端 bundle"；v5 起要看"整条服务端路径是否达到生产安全最小集" —— Key 在服务端文件里明文也算泄漏（Demo 域名一旦公开，代码仓一旦公开，服务端文件的字面量就跟客户端没两样）

### "加注释代替修复"的变体：BFF fallback 是同一个模式（2026-04-21 · v5）

**v3 → v4 的"加 TODO 注释代替迁移" 和 v4 → v5 的"加 BFF 但留 DEMO_FALLBACK_KEY" 是同一个惯性 —— 把安全责任推给"未来的上线节点"：**

- ❌ 坑：v3 的 `AI_API_KEY = 'sk-poe-...'` 被 v4 加上 `// TODO(安全) 上生产前必须迁移` 注释（Key 本身没动）；v4 的 `DEMO_FALLBACK_KEY = 'sk-poe-...'` 在 v5 也有 `上生产前必须吊销并删除本行` 注释（fallback 本身没删）—— 注释是一样的模板，问题也是一样的
- ✅ 避免：审查时用"硬性字面量"测试 —— 代码里只要还有 `sk-poe-` 或类似密钥字面量被任何执行路径可达地引用，无论多少注释警告、无论在客户端还是服务端，都判未关闭
- **机制化建议**：加 lint 规则禁止 `sk-poe-[A-Za-z0-9_]+` 或 `AI_API_KEY.*=.*["']sk-` 模式；Git pre-commit hook 拦截；`nocheck` 注释要单独 code review 审批

### 产品决策的"激进执行"要留 PR description 或前置 spec 痕迹（2026-04-21 · v5）

**v4 P1-V4-2 建议"`confirmRegenerate` 里加 `setFavoritePersonaIndex(null)`"（轻量方案 A），实施改为"砍掉整个 favorite 功能"（激进方案 B）—— 方向可以，但没有留痕让下轮审查可追溯：**

- ❌ 坑：v5 审查时要专门重新问"为什么 favorite 功能没了"，缺少来自 v4 commit 的交代 —— 是临时规避"重新生成时文案与行为不符"，还是产品定位调整（5 套方案不收敛）？
- ✅ 避免：实施方选比审查建议更激进/更轻量的方案时，**必须在 PR description 或 v5 前置 spec 里留痕** —— "审查建议方案 A 清零；实施选择方案 B 整体删除，因为……"；哪怕一句话也好
- **教训**：审查→修复是双向对话，审查给选项但实施可以选方案外的方案；这个"选方案外"的决策必须可追溯，否则下轮审查要重新挖动机

### 布局重构必须扫完所有上游反馈点才算完成（2026-04-21 · v5）

**从左右分栏改单页栈式 + 阶段 3 折叠采集区是合理方向，但**实际执行时忘了扫"老布局里哪些组件在承担信息展示职责"**：**

- ❌ 坑：老 `analysis-output-panel.tsx` 的 else 分支（空状态）里有"等待 AI 生成 → 点击左栏「开始 AI 分析」"的大图标引导 + "已收集 N/MIN-MAX 账号"超限警告；新布局把整个 else 分支直接删为 `null`，行动引导**完全消失**，新用户采集完 5 个账号后不知道下一步点哪
- ✅ 避免：重构前先 grep "旧布局里空状态/占位/引导"等关键词 —— `MIN_ACCOUNTS` / `MAX_ACCOUNTS` / `empty` / `placeholder` / `引导` / `提示` —— 列出清单；每一项在新布局里找到承接位置或明确删除理由；不要"随手删了事"
- **sticky 容器的陷阱**：从"内部滚动"（人设卡 `h-full overflow-y-auto`）改到"整页滚动"（`ip-tab.tsx` 外层 `h-full overflow-y-auto`）时，所有 `sticky` 元素的相对容器会意外上移；要检查每个 sticky 元素是否仍粘在预期容器

### 审查当天就动手修能把修复率推到 90%+（2026-04-21 · v5）

**v4 审查报告 04-21 上午写完，工作区 20+ 文件未提交改动显示团队下午就动手 —— v5 同日审查（12 小时内）修复率达 92%：**

- 执行力量化信号：连续三轮 88% → 83% → 92%，越来越高
- 机制：v4 审查时分批次（Batch 1 安全阻塞 + Batch 2 学习成本 + ...），这使得实施方能按批次优先级并发攻关
- 但速度高会带来 v5 的观察：激进决策（砍 favorite）和未承接反馈（空状态删除）—— **快不等于对**，所以下一轮审查要同日做、在同一工作区未提交状态下审

### 反模式会跨模块复用，写第一版时就要扫一遍历史 lessons（2026-04-21 · topic-research v1）

**topic-research v1 首轮审查发现 xhs-ip v2-v5 已解决过的 3 个反模式被完整重演：**

- ❌ 坑：topic-research v1 出现 3 个 xhs-ip lessons 已明确警示过的模式 —— (1) `classifyStreamError` 用 `includes('429' / 'timeout' / '限流')` 字符串匹配（v5 P2-V5-3 已要求改 code）；(2) 5+ 处 `console.error` 无 NODE_ENV 守卫（v5 P1-V5-2 已沉淀）；(3) persist 无 partialize，`loading + sessionId` 临时状态被持久化（v3/v4 Blob URL 场景已警示持久化 sanitize）
- ✅ 避免：写新模块第一版时 **系统性 grep 历史 lessons 的关键词** —— `NODE_ENV` / `partialize` / `includes('429')` / `blob:` / `sessionId` / `DEMO_FALLBACK` —— 做一轮"反模式自检"再提 MR
- **机制化建议：** lint rule 禁止 `console.error.*'` 模式直接调用（强制走 `logError` 封装）；新建 zustand persist store 时默认模板带 `partialize`（缺省 sanitize + TODO 注释让 reviewer 显眼）；stream 错误分类默认从 `error.status / error.code` 读，若需要字符串匹配要单独加 eslint-disable 注释

### 学习成本三门槛是通用产品框架，不只是 xhs-ip 专属（2026-04-21 · topic-research v1）

**xhs-ip v4 lessons 沉淀的"门槛 ① ZIP 从哪来"在 topic-research 上再次出现：**

- ❌ 坑：topic-research `TopicResearchEmpty` 的 Chrome 插件下载按钮 `onDownloadClick` 未传，`InstallGuideModal` 的 `downloadUrl` 也没调用方配置 —— 新用户点下载按钮完全无反应，和 xhs-ip v4 P1-V4-1 的"Popover 写'插件导出的 ZIP'但没下载入口"一个模式
- ✅ 避免：任何依赖外部插件 / 工具 / 示例数据的 UI 都要按"三门槛"自检 —— (1) 外部依赖从哪来（下载/教程/示例）；(2) 数据上传后怎样算有效（计数 + 下限 + 上限）；(3) AI 等待时间（动态估时 + 已耗时）
- **通用性：** 三门槛不只适用于 xhs-ip 或小红书场景 —— 任何"离线采集 + 上传 + AI 处理 + 结果展示"的工具链都会撞同样三处；归到 `global/design-patterns.md` 作为通用模式更合适

### 新模块首轮审查的"死字段"检测（2026-04-21 · topic-research v1）

**topic-research `TopicDirection.keywordsUsed / demandStage` 被 hook 解析并落库，但 UI 组件只渲染 `content`，两个字段完全 dead：**

- ❌ 坑：字段已经从 Agent 响应拿到了，但 UI 没承接；等于白白花 token、白白占 store 大小
- ✅ 避免：首轮审查必查"类型定义的每个字段是否有 UI 消费方" —— grep 字段名找 reader，没 reader 就是 dead field
- **决策模板：** 死字段必问 PM —— 是「UI 规划没做」还是「其实不需要」？默认推荐"展示"（keywordsUsed 做 tooltip / demandStage 做 chip），因为解析链路已经跑通了，删掉可惜
- **关联 xhs-ip v4 lessons:106-112「三值类型只用一值」：** 两者都是"writer 端和 reader 端不一致"的类型演进债

### 流式任务的组件卸载 abort 语义要想透（2026-04-21 · topic-research v1）

**topic-research `useAiGenerate` 的 cleanup 会 abort → 触发 onError → `finalizeError` → 清 sessionId + 写 error 态：**

- ❌ 坑：用户在 step2 loading 期间路由跳走（或浏览器切 tab），组件卸载 → SSE abort → onError → status='error' + sessionId 清空；回来后 `useTopicStreamResumption` 因 sessionId 被清无法恢复，用户必须手动"失败重试"
- ✅ 避免：流式任务的 abort 要区分 **3 种语义** —— (1) 用户主动中断（需要写 error + 清 sessionId，因为用户不想继续）；(2) 组件卸载但任务应继续（只断前端连接，不清 sessionId 不改 status，让服务端继续生成，下次挂载靠 sessionId 恢复）；(3) 页面销毁且不再回来（等同于主动中断）
- **Next.js 16 cacheComponents 不是借口：** 当前 keep-alive 恰好缓解这个 bug，但一旦路径从 cacheComponents 排除或配置关闭，立即暴露 —— 不能依赖环境配置来掩盖 hook 层的语义缺陷
- **修复模板：** `useEffect` cleanup 里调 `stream.close()`（只断前端 transport），不调 `abort()`（后者会触发 onError 链路）；用户显式取消时才调 `abort()`

### 七段式审查不足以发现"PRD 规则实现偏差"，必须配对 QA 测试用例逐条对齐（2026-04-21 · topic-research v1+TC）

**v1 首轮审查按标准七段式（基线 / 新发现 / 产品总结 / 架构总结 / 批次 / 硬约束 / 优化机会）覆盖了产品体验 + 架构双角度，挖了 15 条问题；但拿到 QA 提供的 126 条测试用例对齐后又挖出 15 条全新 gap，其中 2 条 P0：**

- ❌ 坑：v1 报告里判定 step2 AnalysisBanner "绿/橙配色 OK"、step2→step3 按钮"MIN_STEP2_COUNT=3 设计合理" —— 但对照 TC115/TC116/TC117 才发现 PRD 明确要求 **3 档规则**（<3 红阻止 / 3~4 黄警告 / ≥5 绿），代码实际是 **2 档**（MIN=3 同时承担"禁用下限"和"警告边界"），count=4 时显示绿色（应黄色）、count<3 时只置灰无红色提示
- ❌ 另一坑：v1 判定 step1Alert "文案清晰"，但对照 TC096（评论 ≥30 但无搜索词）才发现：代码按钮置灰条件检查了 keywords 但 alert 分支只检查 comments → **用户只导入评论不导入搜索词时按钮禁用但完全无提示**，彻底困惑
- ✅ 避免：**审查报告的"最后一节"固定做 QA 测试用例对齐** —— 从产品同学拿 PRD 和测试用例表，逐条比对代码实现；如果测试用例暂未产出，也要拿 PRD 的"功能点清单 / 边界条件 / 错误分支"做类似对齐
- **机制化：** 审查 workflow 增加 "第八章 · 测试用例对齐审查"（或"第八章 · PRD 功能点对齐"），不管有没有 QA 用例都必须跑一遍；v1→v2 的审查节奏中，v2 准入条件包括"前一轮 TC 对齐发现的 P0 全部关闭"

### 单阈值承担多语义是经典反模式（2026-04-21 · topic-research v1+TC）

**topic-research `MIN_STEP2_COUNT = 3` 同时管"step2→step3 禁用下限"和"AnalysisBanner 警告边界"两个语义 —— TC 一对齐立刻暴露：**

- ❌ 坑：`use-topic-action-button.ts:58` hasEnoughStep2Data = every(arr >= MIN_STEP2_COUNT) → 控制按钮 disabled；`topic-research-step2.tsx:34` warning = count <= MIN_STEP2_COUNT → 控制警告配色；同一个数值管两件事，要改警告边界就会改坏按钮禁用，反之亦然
- ✅ 避免：一个常量名承担一个语义；类似 `MIN_STEP2_COUNT` 要拆成 `MIN_STEP2_GENERATE`（生成下限）+ `MIN_STEP2_HEALTHY`（健康阈值）
- **识别信号：** 当 PRD 规则出现 **N 档阈值**（红 / 黄 / 绿 / 禁用），代码里任何一个 "某个常量同时用在 >= 判断和 <= 判断" 都是候选反模式，要预警拆分

### "解析落库但 UI 不渲染"有两种变体：死字段 vs 缺 UI（2026-04-21 · topic-research v1+TC）

**v1 P1-T1-4 发现 `TopicDirection.keywordsUsed / demandStage` 解析了但 UI 没渲染 —— 当时判定是**死字段**；但 TC 对齐后发现 `dropdownKeywords` 是另一种变体：**

- ❌ 坑：dropdownKeywords 从 step1.keywords 镜像到 store，UI 按普通 TagColumn 直接渲染；TC114 要求"与三类标签内容匹配的下拉词排前 + 紫色高亮 + N/M 匹配计数" —— 代码**完全没有匹配逻辑**。这不是"字段多余"（类型没问题、数据流通顺），而是**UI 缺功能**
- ✅ 避免：发现"字段被解析落库但 UI 不消费"时，下一步必问 PM 两个问题：（1）是产品规划要做但没做？→ 补 UI（本例）；（2）还是真的不需要？→ 删字段（v1 keywordsUsed 场景）
- **决策表：**
  
  | 情况 | 证据 | 动作 |
  |---|---|---|
  | 数据有消费方但样式/排序不对 | TC / PRD 明确要求 | 补 UI 功能（P1 优先级） |
  | 数据无任何消费方且 PRD 未提 | grep + PM 对齐确认不需要 | 删字段（代码瘦身） |
  | 数据无消费方但 PRD 提了将来要做 | 未开发 | 加 TODO + 保留字段，进 backlog |

### 分析过期 + 任务幂等是"追加导入"场景的两个高频漏洞（2026-04-21 · topic-research v1+TC）

**TC079 揭示 topic-research 的追加导入流程没有分析结果过期提示 —— 用户追加完评论后如果不重新分析，AI 会用旧 step2 标签去生成选题，结果完全不反映新数据：**

- ❌ 坑：`applyToTopicResearchStore` 只改 step1 数据，完全不触碰 step2.status；用户点"继续导入"加了 10 条新评论 → step2.painPoints 还是旧数据产出的 → 点"生成选题"得到的是基于旧洞察的选题方向
- ✅ 避免：任何"有下游分析 + 支持追加导入"的模块，都要有 **过期标记链**：
  1. store 加 `step2.isStale: boolean` / `step2.baselineHash: string`（追加前记录当时 step1 数据 hash，追加后若 hash 变化就 stale）
  2. step2 UI 显著位置（如顶部 banner）显示"已导入新数据，当前分析结果可能不准确 · [重新分析]"
  3. 可选：step3 生成按钮 disabled 直到重新分析（激进方案，与产品取舍）
- **关联 `createTopicResearchTask` 幂等问题（v1 A3 架构债务）：** 如果重新分析会再次调 task/create 产生新 taskId，需要前端缓存或后端幂等；这是"追加导入"链路的另一个漏洞

### "PRD 不做清单"的违反比功能偏离更严重（2026-04-24 · my-content v1）

**xhs-ip v5 lessons "产品决策的激进执行要留痕" 首次用在"PRD 明确说不做"的场景 —— my-content v1 一次性违反了 4 项"不做"约束：**

- ❌ 坑：PRD §7 "不做的事" 清单里写 "用户文件夹 / 标签 —— 仅用自动分组 + 筛选"、"AI 分析" —— 实施做了完整 folder CRUD 系统（store 4 个 action + 7 类 folderId + 树形 UI）和 2 类 AI 产出实体（TopicDirectionEntity / PersonaEntity）。另外 PRD §2 "老分组完全不动" 被 hiddenMenuItems 隐藏两项绕过；PRD §3 "新增分组 + 两菜单" 被合并成单菜单
- ✅ 避免：**审查报告第一章固定对照 PRD 的 §2（变更范围表）、§4（实体列表）、§7（不做清单）做"计划 vs 实际"对齐表** —— 每一条范围约束都扫一遍代码是否遵守
- **PRD 偏离的严重性分级：**
  
  | 类型 | 严重度 | 判定 |
  |---|---|---|
  | 实施功能比 PRD 少 | 🟡 正常 | 降级或延期 |
  | 实施功能比 PRD 多但符合精神 | 🟠 需留痕 | PR description 解释动机 |
  | **实施功能违反 "不做" 清单** | 🔴 极严重 | **必须 PM 决策后再推进** |
  | 老页面/老菜单被改动 | 🔴 极严重 | 违反"老功能零改动"原则 |

- **机制化建议：** PRD 模板增加 "§N 范围约束检查清单"，每项用 ✅/❌ 打勾形式让 reviewer 直接对照；审查报告第一章第一节固定做这个清单的 diff

### "老菜单隐藏"是"老菜单不改"的隐形违反（2026-04-24 · my-content v1）

**MainLayout.tsx 的 `hiddenMenuItems` 被当成"无伤大雅的配置"使用，但它本质是改变老页面的可达性：**

- ❌ 坑：PRD §2 明确说 "老分组「我的资产」完全不动"、"老页面 `/my-collection`、`/materials` 完全不动" —— 实施把 `my-collection` + `materials` 加入 `hiddenMenuItems`，虽然路由和 pages 文件没改，但用户从侧边栏看不到入口 = **实际不可达**。一行注释"我的采集/素材中心已迁入「我的内容」分组"来解释（但 PRD 从未规定要迁入）
- ✅ 避免：审查时扫 `hiddenMenuItems` / `featureFlags` / `menuVisibility` 等配置数组的 git diff —— 这些"配置态"改动和"代码态"改动同样改变产品行为
- **判定原则：** 用户从 UI 路径能否到达老功能 = 老功能是否被动 —— 隐藏菜单、改 CSS `display: none`、feature flag 默认关闭，全部等同于"改动老功能"

### 学习成本门槛 ① "外部依赖从哪来" 跨模块第 3 次重演 —— 应升级为机制化约束（2026-04-24 · my-content v1）

**连续三轮审查（xhs-ip v4 P1-V4-1 · topic-research v1 P0-T1-2 · my-content v1 P1-M1-1）都发现同一模式：EmptyState 只写"加载示例数据"，无插件下载 / 教程 / 帮助链接入口。**

- ❌ 坑：my-content 9 个 tab 的 EmptyState 函数几乎一字不差（"还没有 XX" + "加载示例数据"按钮），所有需要插件采集的 tab（笔记/账号/评论/下拉词）都没告诉用户"插件从哪来"
- ✅ 避免：**沉淀为组件库约束** —— 在 `@lnct/ui` 里做 `<EmptyStateWithPlugin>` 组件，props 强制要求 `pluginDownloadUrl` / `tutorialUrl` / `sampleAction` 三个入口；凡是依赖插件数据的页面必须用这个组件，无法"忘记"下载入口
- **升级为 lint rule 的时机：** 如果 v2 审查 my-content 时第 4 次重演，强制推动 UI 组件库约束或 ESLint 规则禁止 `EmptyState` 自定义实现

### 死按钮反模式的两种变体（2026-04-24 · my-content v1）

**topic-research v1 P0-T1-2 沉淀的"死按钮（空 onClick）"在 my-content v1 以两种变体重演：**

1. **显式死按钮** · `raw/audios-tab.tsx:132-134` 的"试听"按钮完全没 onClick handler → 点击零反应
2. **隐式死按钮** · EmptyState "加载示例数据"按钮 onClick 指向 `loadSampleData`，但 `store.ts:174-175` 首行 `if (get().sampleLoaded) return` + `clearAll` 保留 `sampleLoaded: true` → 用户清空或删光某分类后按钮点击**无声失效**

- ✅ 避免：写完按钮 onClick 后必做"最坏路径试点" —— 模拟用户完成该 action 可能的所有前置状态（刚打开 / 已有数据 / 全删了 / 清空后），确保按钮在每种状态下行为合理
- **关联 xhs-ip v4 lessons："加注释代替修复"不算关闭问题**：本例 `loadSampleData` 的 `sampleLoaded` 守卫是"性能优化"的合理设计，但副作用是"清空后再加载"路径死锁，需要在守卫下补 `reloadSamplesFor(emptyCategory)` 或让 EmptyState 按钮走 `reloadSamples` 而非 `loadSampleData`
- **机制化建议：** 按钮 onClick 指向的 store action 如果有 guard（if return / if throw），action 名称必须反映语义（`loadSampleDataIfNotLoaded` 比 `loadSampleData` 更诚实）；或 guard 不成立时 toast 反馈为什么没执行

### 审查报告第一章固定做 "PRD §N 清单 diff"（2026-04-24 · my-content v1）

**topic-research v1+TC 沉淀的 "七段式审查不足以发现 PRD 规则实现偏差，必须配对 QA 测试用例" 这次进一步升级：**

- ❌ 坑：如果 v1 审查不做 PRD §2/§4/§7 的清单对齐，4 项范围边界违反都会藏在"代码看起来合理"的表面下 —— 实施文件夹 CRUD 看起来"为产品完善性加分"，但 PRD 明确说不要
- ✅ 避免：审查报告"一、基线对比"章节：有历史基线时做 v(N-1) 修复率 · **无历史基线时强制做 PRD 清单对齐表**（变更范围 · 实体范围 · 组织策略 · 文件组织 · 学习成本三门槛 · 验收清单），五表并行
- **模板固化：** 写了 my-content v1 之后，"一、基线对比"这节的格式已经稳定可复用，将来所有首轮审查都用同一个 5 表格式

### Zustand selector 里用 `?? []` fallback 会触发无限循环（2026-04-24 · my-content v1 修复）

**`useMyContentStore((s) => s.recentlyAddedIds.notes ?? [])` 在 `notes` 为 undefined 时每次 render 返回新 `[]` 引用，React 18+ `useSyncExternalStore` 检测快照变化 → 无限循环报错 "The result of getSnapshot should be cached to avoid an infinite loop"：**

- ❌ 坑：selector 看起来无害的 `?? []`（或 `?? {}` / `?? new Set()` / `.filter(...)` / `.map(...)`），每次调用生成新引用 → Zustand `Object.is` 对比判定"变了" → 触发重渲染 → selector 再跑一次 → 又一个新引用 → ∞
- ✅ 避免：
  1. **把 fallback 提到模块顶层做稳定引用** —— `const EMPTY_IDS: readonly string[] = []` 然后 selector 写 `?? EMPTY_IDS`
  2. **只 select 原值，派生在组件里 useMemo** —— `const raw = useStore(s => s.maybeArr); const arr = useMemo(() => raw ?? [], [raw])`
  3. **用 useShallow 做浅对比** —— `useStore(useShallow(s => s.maybeArr ?? []))`（Zustand 4.4+）
- **识别信号：** selector 函数体里只要出现 `?? []` / `?? {}` / `.filter` / `.map` / `new Set` / `Object.entries` 等**每次返回新引用的操作**，都应触发警觉 —— 不是说一定有 bug，但需要检查依赖链是否会反复触发
- **关联机制：** Zustand 默认用 `Object.is` 比较，严格引用相等；要"内容相等"必须显式用 `useShallow` 或自己 useMemo 稳定化

**诊断速记：** 一旦报 "getSnapshot should be cached"，先 grep 所有 `useMyContentStore((s) => ... \?\? \[\]|\?\? \{\}|\.filter|\.map|new Set)` —— 九成就在这些位置

---
*最后更新：2026-04-24（my-content v2：半成品感五根因 + 功能闭环缺失反模式）*

### "功能闭环缺失" = 比"加注释代替修复"更隐蔽的半成品模式（2026-04-24 · my-content v2）

**xhs-ip v3-v5 沉淀的「加注释代替修复」反模式是**代码里的坑**（字面量仍可被执行路径引用）；my-content v2 发现一个更隐蔽的变体：**

- ❌ 坑：store 里定义了 `moveToFolder` / `renameFolder` action，UI 里完全没有对应入口 —— 功能"上了"但用户用不到，demo 时一看就知道是半成品
- 同场景还有：`clearAll` action 存在但无 UI 入口 · `loadSampleData` 守卫导致清空后不能重新加载（v1 P0-M1-5 修过但暴露出同类模式）
- ✅ 避免：审查时必查 "**store 有 N 个 action，UI 有 M 个触发点，N > M 的差值是什么？**" —— 差值就是半成品区域
- **诊断命令：** `grep -n "^[[:space:]]*[a-z]*:.*=>" stores/xxx.ts` 列出全部 action，再在 components 目录 grep 每个 action 名的调用方；调用数为 0 的 action 就是嫌疑
- **与 xhs-ip 对照：** xhs-ip 的 `cancelAnalysis` 早期也是"定义但无入口"，后来加了取消按钮闭环。所以这个反模式不止 my-content，建议每个模块的最后一轮审查都跑一次差值分析

### URL 同步是前端模块"成熟度"的硬指标（2026-04-24 · my-content v2）

**xhs-ip 和 topic-research 都用 URL state 承载内部 tab，my-content v1/v2 仍是 useState —— 刷新回默认、链接不可分享、浏览器后退失效：**

- ❌ 坑：my-content v2 发现 `const [treeSel, setTreeSel] = useState(...)`，页面有 12 类 tab + 多级文件夹状态，全部藏在 React 局部状态；演示者分享 URL 给观众，观众打开看到的是默认 notes，完全错位
- ✅ 避免：**任何"有多 tab / 多状态切换 / 可分享链接"的页面，状态必须同步到 URL searchParams**。`next/navigation` 的 `useSearchParams + router.replace` 成本很低（一个 hook + 一次 effect），但一旦做了整个模块的成熟度上一个台阶
- **判定原则：** 如果用户可能说"刚才那个页面再看一眼"，就需要 URL state；如果只是"这个页面打开看一下就关掉"，useState 够
- **反例教训：** my-content 花了精力做 folder 层级导航，但 folder state 丢在 useState 里 → 用户建了"618 筹备"文件夹，下次打开还得手动点进去找，变相把"文件夹"的价值打了对折

### "半成品感"的诊断框架：五维度扫（2026-04-24 · my-content v2）

**审查时如果用户反馈"感觉是半成品"而非具体问题，按这五个维度扫一遍根因：**

| 维度 | 典型症状 | 诊断信号 |
|---|---|---|
| ① **导航层重复** | 左右栏功能重叠 / 面包屑和 tabs 双份 / 入口分散多处 | 用户能用两条路径完成同一任务 |
| ② **实体平铺无主次** | 10+ 类实体全部平级 / 没有二级分组或分组语义错 | 左栏 / tab 列表超过 7-8 项且无内在关联 |
| ③ **PRD 规定的筛选缺失** | 搜索只有关键词，缺时间范围 / 归属 / 热度等 | 核心业务流"按 X 找 Y"不能执行 |
| ④ **跨模块/跨分类关联 UI 不接** | 数据模型有 sourceId/authorId 等字段但 UI 不跳 | 用户要穿梭多个 tab 才能完成一个任务 |
| ⑤ **功能闭环缺失** | store action 多于 UI 入口 / 有数据结构没使用 | `grep action 调用方` 发现死代码 |

**使用方法：** 审查报告第二章固定做"半成品五根因对照"，每项标 🔴/🟡/🟢 + 证据 + 修复成本估算 + 修复后体感提升评分（🔥🔥🔥）
- **产出：** 用户能直观看到"消除半成品感的最小集是什么 · 要多久"

### 跨模块反模式的「正向闭环」也要记录（2026-04-24 · my-content v2）

**过去 lessons 主要记录**失败模式**，my-content v2 出现一个**成功闭环**值得记录：**

- ✅ **学习成本门槛 ① 跨模块首次闭环** —— xhs-ip v4 P1-V4-1 首次提出 → topic-research v1 P0-T1-2 重演 → my-content v1 P1-M1-1 第 3 次重演 → **my-content v2 团队主动抽出 `CollectionEmptyState` 组件并在 9 个 EmptyState 统一接入**
- 意义：跨模块 lessons 的价值需要"第 3 次/第 4 次重演"才能凸显；一旦抽出共享组件（而不只是文档警告），反模式就被机制化消除
- **记录原则：** 修复率表格中除了统计"哪些问题没修"，也要突出"哪些跨模块反模式首次闭环" —— 这是团队成熟度的量化信号
- **升级建议：** 任何跨模块 3 次以上重演的反模式，修复方案必须上升到 `packages/ui` 或 `@lnct/utils` 层级（而非只在单模块 fix）
