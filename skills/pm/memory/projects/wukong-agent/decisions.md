# wukong-agent 项目技术决策记录

> 记录 wukong-agent 项目特定的技术决策和理由。

## 技术选型决策
- **Motor + MongoDB** 作为唯一主库（非关系型，适合记忆/事件/审计多态结构）
- **Pydantic Settings 单例** 作为全局配置，通过 `get_settings()` 获取
- **AES-256-GCM** 作为凭据加密算法，64 位 hex 密钥

## 架构决策

### 统一 Agent Loop（qinghai_loop）
- 所有输入（IM 消息 / 外部事件 / 心跳）汇聚到 `src/runtime/loop.py`
- 不按通道分叉逻辑，由 Gateway 归一化为事件后注入
- 好处：对话/记忆/安全层不感知来源通道

### 多 IM 通道策略
- Telegram 为主通道（`gateway/bot.py`）
- 飞书为第二通道（`gateway/lark_bot.py`）— 同层级与 TG 并列
- 企业微信 作为 integrations/ 的外部集成（不在 gateway 层）
- **未决：** 三者的能力一致性（命令、媒体、身份）由谁保证

### 记忆四分类
- 短期（内存）/ 长期（MongoDB）/ 情景 / 能力
- **未决：** 情景与能力记忆的写入触发、检索策略

## 数据方案决策
- MongoDB 作为记忆 / 会话 / 审计统一存储
- upsert 原子更新模式（见 CLAUDE.md 示例）

## 审查记录

### 2026-04-17 全面审查
- **报告：** `docs/superpowers/reviews/2026-04-17-全面审查.md`
- **范围：** 底层架构 + TG/飞书/企微三通道 + Dashboard
- **基线对比：** 04-15 报告 19 个基线问题 — 10 修、3 部分、6 未修
- **新增三大重灾区：**
  1. Dashboard 前后端契约系统性问题（刚改版的后台字段不对齐）
  2. 飞书凭证检测缺失（安全不对称）
  3. 通道抽象缺失（无 GatewayAdapter）
- **第一批修复清单（6h）：** P0-A/B/C Dashboard 契约、P0-D 飞书凭证、P1-A Toast、P1-H 分类缓存

### 2026-04-17 第一批修复 · 已完成（subagent-driven）
- **Plan：** `docs/superpowers/plans/2026-04-17-review-batch-1-fixes.md`
- **Commit 范围：** `d82bc83..e9d085f` — 11 个 commit（6 主 + 5 fixup，直接在 main）
  - `a87bb9f` / `595c520` — P0-A `/api/skills` 加 `enabled` + `call_count`
  - `4fda158` / `967abfa` — P0-B `/api/conversations` 聚合 + `message_count`/`last_active` + `re.escape(q)` 防 ReDoS
  - `5386972` — P0-C 前端 channel `feishu` → `lark`
  - `e9f34e4` / `7fbfc7b` — P0-D 飞书通道凭证检测（含 `credential_manager` TYPE_CHECKING 类型、store 异常保护、未注入告警）
  - `01aae67` / `52bc23e` — P1-A Dashboard Toast（队列上限 5 + `role="alert"` + 中文标点统一）
  - `cead572` / `e9d085f` — P1-H `_classify_scene` 缓存（TTL 5 min + 上限 256 + 最早过期驱逐；非真 LRU）
- **新增测试：** 12 个（5 dashboard + 3 lark + 4 agent core），全绿
- **执行方式：** subagent-driven-development（implementer=Sonnet，reviewer=Opus），每个任务 spec + code quality 双 review
- **非阻塞待办**（下一批或后续规划）：
  - 抽 `src/security/credential_interceptor.py` 消除 TG/Lark ~20 行重复
  - `src/web/static/index.html` 已 1000+ 行，拆 `static/app.js`
  - `tests/test_agent_core.py` 有 4 个 pre-existing 失败（`session_mgr._max_recent_turns` mock 未配）与本批次无关
  - `_classify_scene` 驱逐算法 O(N) min 扫描，规模大了改 `collections.OrderedDict`
  - `dashboard.py` 的 `msg_count` alias 前端迁移完可清

### 2026-04-17 第二批：Dashboard UX 修复 · 已完成（subagent-driven）
- **Plan：** `docs/superpowers/plans/2026-04-17-dashboard-ux-batch-1.md`
- **Commit 范围：** `3645f8f..048fee9` — 9 个 commit（7 主 + 2 fixup）
  - `6cb59cc` / `d2b5eaf` — P0-D1 memories 字段 `id` → `_id`（含防回归断言）
  - `1de20fe` — P0-D2 episodes 返回 `_id` 防 Alpine key 漂移
  - `0555401` — 反馈 1 会话切换聊天自动滚到底（`x-ref="chatBox"` + `$nextTick + setTimeout(50)`）
  - `b8ec835` / `47d47f2` — 反馈 2 时间统一 ISO 8601 + Z + 修复东八区时差（`_iso` helper + `formatChatTime` HH:MM 本地）
  - `82a7771` — P1-D4 用户页 ID `telegram_user_id` fallback
  - `ff047fc` — P1-D5 记忆 Modal 必填校验
  - `048fee9` — P1-D3 memories 真分页 `{items, total}`
- **新增测试：** 7 个（TestApiMemories ×2、TestApiEpisodes ×1、TestIsoHelper ×4），20 passed 全绿
- **跨 batch 复用：** `re.escape(q)` ReDoS 防护（上批 Task 2）+ `showToast`（上批 Task 5）+ `_iso` helper 一次定义 9 处替换
- **非阻塞待办：**
  - `tests/test_gap_detector.py` ImportError 是 pre-existing
  - `conversations` / `users` / `skills` 三个端点尚未分页
  - 聊天 `setTimeout(50)` 滚动可改 `IntersectionObserver` 更稳

### 2026-04-18 Dashboard 定向审查（模式 B）
- **报告：** `docs/superpowers/reviews/2026-04-18-dashboard-ux.md`
- **方式：** Playwright（channel='chrome'）+ 系统 Chrome，20 张截图（PC 1440 / Mobile 375 × 10 页/态），脚本 `/tmp/wukong-dashboard-shots/shoot.py`
- **结论：** 04-17 第二批修复 7 项无回归；新发现 8 P0 + 5 P1 + 7 P2，重灾区是「契约/渲染层」
- **P0 清单（第三批修复目标）：**
  1. 概览「消息数」永远 0 — 后端 `message_log` vs 前端 `messages` key 错位（index.html:96）
  2. 趋势图空白 — `d.count || d.value` 对 0 值 falsy（app.js:513），改 `??`
  3. 工具图空态无 fallback（app.js:566）
  4. 会话 channel 归类全错 — 代码判 `^lark_` 实际数据 `lark:`（dashboard.py:142/145/174）
  5. 审计详情永远 `-` — 后端 `detail` vs 前端 `log.details`（dashboard.py:250 / index.html:509）
  6. 审计 1075 条只渲染 1 条 — projection 剥了 `_id`，`:key="log._id"` 全 undefined（dashboard.py:244 / index.html:505）
  7. 用户页表头/内容错位 — `<tbody>` 非法嵌套（index.html:412-456）
  8. Mobile <768px 完全不可用 — sidebar 220 固定无 breakpoint
- **三批修复建议：**
  - Batch 3A（~4h）契约 & 渲染：P0-1~7 + P1-1/2（Escape 关弹窗、顶栏搜索置灰）
  - Batch 3B（~3h）移动端基础适配：P0-8 + grid 响应式
  - Batch 3C（~6h）体验增强：合并弹窗、uid tooltip、Markdown 渲染、action 动态化
- **回归基线：** 把 `/tmp/wukong-dashboard-shots/shoot.py` 迁到 `scripts/dashboard_shots.py` 作第三批前后对比基线
- **非阻塞观察：**
  - 技能全 disabled + call_count=0：学习层 `src/learning/` 统计链路可能断，不属于 Dashboard 职责
  - `api_stats_tools` fallback except `pass` 建议改 log warning
  - Alpine 升级到 3.14+ 后可去掉 `selectedIdentities = new Set(...)` workaround

### 2026-04-20 Batch 4A · 全面审查治理余震修复 · 已完成（subagent-driven）
- **Plan：** `docs/superpowers/plans/2026-04-18-review-batch-4a-fixes.md`（1073 行，6 Task）
- **Commit 范围：** `11b4dd4..dc60d90` — 10 个 commit（6 主 + 4 fixup）
  - `11b4dd4` / `6b06fe5` — Task 1 P0-A prompt conclusion 移除（+ nit: 合并重复测试到 TestPromptBuilder 类）
  - `7acf4b2` / `aa84bbe` — Task 2 P0-B operation_log 补 3 个索引（tool_success/user_time/ttl 30 天）+ COLLECTION_NAMES 补齐（+ nit: 索引精确 ==，去掉 in 子串）
  - `3965ff0` / `2df7409` — Task 3 P0-D scripts/restart.sh + /api/system/health + 前端徽章（+ nits: xargs kill 安全/pgrep +subscribe 精确/_iso 复用/catch console.warn）
  - `988e5cc` — Task 4 P2-9 skills/learned 文档迁移；**按事实纠正 plan**：实际磁盘没有 wukong_evolution_protocol 独立目录，真文档类是 `agent_reach`（只有 README.md），migrate 到 `docs/archive/skills-learned-docs/`
  - `384bc9a` / `8e323a3` — Task 5 P0-C 图片聚合改 images 累积列表（跨 5 文件：person_handler / bot / lark_bot / loop / test）（+ nit: pop image_media_type 一起清理孤字段）
  - `dc60d90` — Task 6 P2-8 api_stats_tools fallback 改 log.warning + exc_info
- **测试：** 367 passed（基线 358 + 9 新增）全绿，无 regression
- **执行方式：** subagent-driven-development，Sonnet implementer（Task 1/2/3/5）+ Haiku（Task 4/6 简单任务）+ Opus reviewer（spec + quality 双阶段）；每 Task 单轮 review + fixup
- **final reviewer 验收：** ✅ 可发布，6 项 P 问题闭环；images 链路四处同步验证、/api/system/health 路由验证、operation_log 索引验证、restart.sh +x 权限验证
- **运行时生效：** 以上改动（prompt / 索引 / 多图 / restart 脚本）需 `./scripts/restart.sh` 重启主进程才在 runtime 生效；主进程当前仍跑 04-18 15:30 启动的旧代码
- **按事实纠正 plan 的案例：** Task 4 的 DOC_SKILLS 清单从 plan 推测的 [wukong_evolution_protocol, 悟空技能沉淀方案] 改成实际磁盘存在的 [agent_reach]；skill_matcher/wukong_evolution_protocol.md 作为内嵌参考文档保留
- **非阻塞待办（Batch 4B 候选）：**
  - `src/web/dashboard.py:388` 附近 `datetime.utcnow()` DeprecationWarning（非 4A 引入）
  - `scripts/migrate_skills_learned_docs.py` 可归档到 `scripts/archive/`（避免误执行）
  - operation_log 建议加 `session_id` 字段关联对话（code review 提到）

### 2026-04-20 Batch 4B · 飞书对齐 + 中文召回 + 通道化 + Dashboard 体验 + 工程清洁 · 已完成（subagent-driven）
- **Plan：** `docs/superpowers/plans/2026-04-20-review-batch-4b-fixes.md`（1073 行，7 Task + 收尾 smoke）
- **Commit 范围：** `dc60d90..4980f97` — 12 个 commit（6 主 + 5 fixup + 1 之前 4A runtime 补）
  - `402de78` / `5f602b7` — Task 1 P1-A Lark 文件 50MB + MIME 白名单（+ nit: `_reject_file` helper / unlink 安全 / patch scope 精确化）
  - `aec16bd` / `a7e5fe8` — Task 2 P1-B Lark MediaProcessor 必填构造注入（+ nit: 去 Optional 兜底静默 new / `_mp` → `_media` 与 TG 对齐 / import 上移）
  - `3723219` / `389907f` — Task 3 P1-C LTM vector fallback + 跨源 dedup（**关键决策**：seen_texts 预装 keyword 的 `key：value` 形式；方案 A 改装配顺序前移 vector_store 取代后置注入私有属性）
  - `11d5da1` / `d57a687` — Task 4 P1-E PromptBuilder channel 参数（telegram 4096 + Lark Markdown；`getattr→trigger.channel or "default"`）
  - `87c8c56` — Task 5 Dashboard 纯前端三合一（:title="conv.uid" + 首次自动选会话 + 合并/拆分 Alpine Modal 替换原生 confirm/prompt）
  - `66fb3c3` — Task 6 工程清洁（4 处 utcnow→now(timezone.utc) / operation_log.log 加 session_id 可选 / migrate 脚本 `git mv` 归档 scripts/archive）
  - `b543c3c` — restart.sh venv 支持（4A runtime 发现）
  - `4980f97` — restart.sh bash 中文邻接 bug（4B smoke 发现；`$OLD_PIDS，` 中文逗号触发 UTF-8 贪婪变量名解析，改 `${OLD_PIDS}`）
- **测试：** 381 passed（基线 367 + 14 新增）全绿，无 regression；ruff clean
- **执行方式：** subagent-driven-development，Sonnet implementer × 5 + Haiku × 1（Task 6）+ Opus reviewer × 11（6 spec + 5 quality，Task 4 合并单轮 combined review）
- **final reviewer 验收：** ✅ 可发布；全面审查报告 P0/P1 全部清零，剩余为 P2/P3/架构观察（Batch 4C 范围）
- **Runtime 生效验证：** `./scripts/restart.sh` 重启，旧进程 1107 → 新进程 10362；`/api/system/health` 返回 `{started_at:"2026-04-20T02:55:30Z", git_commit:"66fb3c3"}`；Telegram + 飞书 WS + Dashboard 全部启用
- **Batch 4A+4B 合计：** 22 个 commit / +23 测试（从 358 → 381）/ 消除审查报告所有 P0+P1（6+8=14 项）
- **非阻塞/架构级遗留（Batch 4C 候选）：**
  - GatewayAdapter 抽象（新能力每次加三遍的根源）
  - MemoryRetriever 聚合封装（core.py 分别调 LTM / vector / episodic 的散点）
  - trace_id 端到端可观测（Gateway → Agent → Tool → Memory 全链路）
  - Dashboard Mobile 响应式（P0-8 Batch 3B 未完）
  - Dashboard 写操作权限模型（P1-F）
  - RiskAssessor 用户工具白名单（P1-D）

### 2026-04-20 Batch 4C · 架构收口 + Mobile/安全 + 通道融合 · 已完成（subagent-driven）
- **Plan：** `docs/superpowers/plans/2026-04-20-review-batch-4c-fixes.md`（9 Task + smoke，~18h）
- **Commit 范围：** `66fb3c3..8de47f9` — 8 个 commit（+ 1 Task 4 无改动，直接复用 4B Task 5）
  - `68b0be2` — Task 1 P0-8 Dashboard Mobile 响应式（sidebar 汉堡 + 表格 overflow + backdrop + 导航项自动关；桌面端完全不变）
  - `55e2e27` — Task 2 P1-F Dashboard 写操作 token + audit（`DASHBOARD_ADMIN_TOKEN` env + `X-Admin-Token` header + 8 写路由全加 Depends + `_audit_write()` 内联复刻 AuditLogger schema）
  - `ca7f1bf` — Task 3 P1-D RiskAssessor `user_whitelisted_tools` 参数（infra 到位，0 调用者等 SecurityGate 激活）
  - **Task 4** P1-H 跨通道身份 UI — **无新 commit**，4B Task 5 已完整覆盖（确认现状：勾选多行→合并按钮→confirm-merge Modal→POST /merge；拆分按钮→split Modal→POST /split）
  - `6d11973` — Task 5 架构观察 2 MemoryRetriever 聚合重构（core.py 2a/2b/2c/2.6 四段 80 行→一行调用；**零行为变化**；AgentCore retriever=None fallback 向后兼容）
  - `e178c97` — Task 6 架构观察 3 SecurityGate 薄封装（credential/risk 委托 + Decision enum + Evaluation dataclass；**不动 loop.py**）
  - `65978a4` — Task 7 架构观察 4 trace_id 端到端（Trigger 加 trace_id + 5 gateway 创建点注入 `uuid.uuid4().hex[:8]` + operation_log/audit 加字段 + 5 处日志 `[trace=xxxx]` 前缀）
  - `1aa9b0b` — Task 8 架构观察 1 GatewayAdapter ABC 预备（基类 + Command dataclass，不强制 TG/Lark 迁移）
  - `8de47f9` — Task 9 P2 三合一（企微 /help 提示 + memory value 展开 + GapDetector log）
- **测试：** 419 passed（基线 381 + 38 新增）全绿零回归
- **执行方式：** subagent-driven，Sonnet × 5 + Haiku × 2（Task 8/9 轻量）+ Opus reviewer × 8；Task 5 做了精细逐行 diff 审计（最高风险重构）
- **final reviewer 验收：** ✅ 可发布；全面审查 2026-04-18 的 **P0 / P1 / 架构观察 4 条全部闭环**，无「说了没动」残留项
- **Runtime：** restart → 进程 21561，`/api/system/health` 返回 `git_commit:8de47f9`；启动日志含 `DASHBOARD_ADMIN_TOKEN 未设置 warning` 验证 Task 2 生效；TG + 飞书 + Dashboard 全部启用零 ERROR
- **Batch 4A+4B+4C 累计：** 30 个 commit / +52 测试（358 → 419）/ 消除审查报告 14 项 P0/P1 + 4 项架构观察 + 若干 P2
- **未激活接口（infra 到位等集成）：**
  - `RiskAssessor.user_whitelisted_tools` → 等 SecurityGate/loop 集成
  - `SecurityGate.evaluate_*` → 等 loop.py 迁移调用
  - `AuditLogger.trace_id` → 等 Dashboard 审计页 column 显示
  - `GatewayAdapter` → 等新通道实现
- **Batch 4D 候选（ROI 排序）：**
  1. 把 SecurityGate 迁入 loop.py（一次激活 whitelist + gate + trace audit 三条链路，~3h）
  2. Dashboard 审计页加 trace_id 列（半天）
  3. GatewayAdapter 落地推迟到新通道（当前无 ROI）

### 2026-04-20 Batch 4D · SecurityGate credential 激活 + Dashboard trace_id 列 · 已完成
- **Plan：** `docs/superpowers/plans/2026-04-20-review-batch-4d-fixes.md`（2 Task + smoke，~3.5h）
- **Commit 范围：** `8de47f9..5ddd939` — 2 个 commit
  - `d3c261c` — Task 1 SecurityGate credential 路径激活：bot.py + lark_bot.py 构造 `SecurityGate(credential_interceptor=ci)` 替代裸 CI，`try_intercept` 直调改 `evaluate_credential`（Decision.ALLOW/CREDENTIAL_CAPTURED/REJECT）；**保留 `self._cred_interceptor` 同一引用** 让现有 mock test 零修改；**行为完全等价** 419 passed 零回归
  - `5ddd939` — Task 2 Dashboard 审计页 trace_id 列：`/api/audit_logs` projection 保留 `trace_id`（只有 doc 里有才写回，避免 None 污染前端）；审计页表格新增 Trace 列（放在操作列后，8 位短哈希 + hover tooltip 看完整值）；新增 `test_api_audit_logs_preserves_trace_id` 锁字段契约
- **测试：** 420 passed（基线 419 + 1 新）全绿零回归，ruff clean
- **执行方式：** subagent-driven；Task 1 Sonnet implementer + Opus combined reviewer（✅ 行为等价无 blocker）；Task 2 subagent 中途 return 未完成，主审接手完成前端 index.html 表格 + commit
- **Runtime：** restart → 进程 26240，`/api/system/health` 返回 `git_commit:5ddd939`；TG + 飞书 + Dashboard 全部启用
- **Batch 4A-4D 累计：** 32 commit / +53 测试（358 → 420 passed）/ 审查报告 P0/P1/架构观察全闭环 + 激活（SecurityGate credential 路径真用上）+ trace_id 前端展示
- **原 4 个未激活接口的现状：**
  - ✅ `SecurityGate.evaluate_credential` → 已在 TG/Lark 激活
  - ✅ `AuditLogger/OperationLogger.trace_id` → Dashboard 审计页可见
  - ⚠️ `RiskAssessor.user_whitelisted_tools` → 仍未用（等 4E 激活需审批 UI）
  - ⚠️ `SecurityGate.evaluate_risk` → 仍未用（同上）
  - ℹ️ `GatewayAdapter` → 等新通道接入（当前 ROI 低）
- **下阶段候选：**
  - Batch 4E（若要）：SecurityGate.evaluate_risk 激活到 loop + RiskAssessor 白名单生效 + 审批请求 UI 链路（需产品侧设计，规模较大）
  - 暂停观察几天真实数据，让 4A-4D 改动跑一跑

---
*创建：2026-04-17*
*最后更新：2026-04-20（Batch 4A-4D 完结，审查报告全闭环 + credential/trace_id 激活到运行时）*

### 2026-04-18 第三轮全面审查（模式 B）
- **报告：** `docs/superpowers/reviews/2026-04-18-全面审查.md`（334 行）
- **范围：** 底层架构 + TG/飞书/企微三通道 + Dashboard + 数据治理 + 学习层
- **方式：** 4 个并行 Explore subagent 分域扫描（架构 / 通道 / Dashboard / 数据治理）+ 主审人工证据核验（person_handler / prompt_builder / memory_extractor / operation_log / collections.py / session_manager / long_term 六处关键文件 + 进程状态）
- **基线对比：** 04-15（19 项）+ 04-17 全面（P0×6/P1×9/P2×12）+ 04-18 Dashboard UX（P0×8/P1×5/P2×7）+ 04-18 数据质量（4 模块全闭环）逐条核对
- **本期 5 批次落地评价：**
  - Batch 1/2/3A/DA/DB+DC+UX 共 34 commit，Dashboard 契约与数据治理都进入运行时可用
  - Telegram 斜杠命令 Plan（04-15）+ Health monitor Plan（04-17）完整落地
  - 飞书补齐凭证检测 + 多媒体 + 双表身份 + 健康监控骨架
- **本期新发现 4 个 P0：**
  1. P0-A prompt_builder.py:158,179 仍告 LLM 用 conclusion，但 memory_extractor.py:4 已禁 → 标记静默丢弃（典型"改 A 忘改 B"）
  2. P0-B operation_log 集合无 index 无 TTL（db/collections.py 未注册）— 新建集合 checklist 不完整
  3. P0-C 图片聚合仍丢图（person_handler.py:46-51 仍单 key 非 list；04-15 P0-1 → 04-17 P0-E → 04-18 仍未修）
  4. P0-D 主进程重启流程手动化，治理窗口期长期"代码改了没生效"
- **三类遗留：**
  1. 契约同步缺口（P0-A/B）
  2. 老三样零进展（P0-C 图片 / P1-2 中文 jaccard / P1-11 策略规则）
  3. 架构观察 4 项零进展（GatewayAdapter / MemoryRetriever / SecurityGate / trace_id）
- **分批修复建议（已写入报告第九节）：**
  - Batch 4A（~3.5h 本周）：P0-A/B/D + 2 个 P2 收尾
  - Batch 4B（~8h 两周）：飞书对齐（typing / 文件校验 / MediaProcessor）+ 多图聚合 + LTM vector fallback + PromptBuilder channel + Dashboard Modal
  - Batch 4C（~2 周 架构级）：Mobile / Dashboard 权限 / RiskAssessor 白名单 / GatewayAdapter / MemoryRetriever / trace_id
- **关键事件：** subagent 之间对 P0-E（图片聚合）判定矛盾（一个说已修、一个说未修），主审亲自读 person_handler.py:46-51 确认仍未修 → 记入 lessons「subagent 交叉验证原则」
- **运行时状态：** logs/startup3.log 04-18 15:30 已重启，本次审查期间主进程活跃（subagent ps 误判为未运行）

### 2026-04-18 Batch DB+DC+UX · 数据治理全量闭环 · 已完成（subagent-driven）
- **Plan：** `docs/superpowers/plans/2026-04-18-dashboard-data-batch-db-dc.md`
- **Commit 范围：** `1669eda..377e53d` — 6 个 commit
  - `1669eda` — T1 episode 写入 gate：episodic.record 内部 `_should_skip` 过滤系统消息/闲聊/shell 原文；outcome="review" bypass
  - `dfcba5a` — T2 audit 分层拆 OperationLogger：新建 `src/security/operation_log.py` + `operation_log` 集合；skill_executor tool_execute 改路由；audit_logs 只留 credential_*
  - `748512b` — T3 memories 约束 + 前端 lesson 分类：memory_extractor 白名单移除 conclusion；**关键发现：session_manager.py:273,284 找到并删除「对话结论_」/「对话话题_」越位写入源**；前端分类下拉/Modal/badge 3 处加 lesson
  - `0da144b` — T4 DC 历史数据清理 4 项合一：memories 删 8 越位 / episodes 归档 152 空 lessons / audit_logs 迁 1074 条 tool_execute → operation_log / skills 迁出 2 文档类到 memories.instruction
  - `38f0c09` — T5 UX source 徽章改色（cyan/fuchsia/zinc 避开 channel 的 blue/purple）
  - `377e53d` — 收尾 fixup：operation_log 改 required + 异常日志 exc_info + session_manager._extract_key_points 死代码整体删除
- **测试：** 357 passed（DA 的 349 + 本批新增/删改净 +8）全绿
- **数据层最终状态：**
  - memories：70（原 75 → 删 8 越位 + 迁入 2 文档类 instruction + 主进程新增）
  - episodes active：81（原 231 → 归档 152）
  - episodes_archive：152（**新集合**，可回滚）
  - audit_logs：4（仅 credential_store）
  - operation_log：1074（**新集合**，工具调用流水）
  - skills：4（迁出 2 文档类）
- **关键设计抉择：**
  - 拆 audit / operation_log 两层集合：审计仅记敏感（风险评估应走 AuditLogger），工具调用流水走 OperationLogger
  - episode gate 在 `episodic.record()` 内部（非 caller 层），单一入口守门
  - memories `conclusion` 不再是合法 category（越位的影子分类，从未在 LLM prompt 中约定）
  - `_extract_key_points` 纯删除而非简化：session_manager 无外部依赖，`_summarizer` 已覆盖摘要功能
- **主进程重启必要性：**
  - 所有代码改动运行时生效都要 `python -m src.main` 重启
  - 历史数据已清理（DC），未来产生的数据由 DB 代码守门
  - 重启前：主进程仍用旧代码写入（会继续产生零星越位数据，但规模小）
- **三批合计收益（对比 04-18 数据审查报告基线）：**
  - memories 47% 越位 → 10% 左右（8 越位删除，lesson 类保留为合法分类）
  - skills 100% "禁用"误导 → 正确显示"草稿" + source 分类
  - episodes 230+ 条流水 → 81 条活跃（纯高质量有 lessons 或 review），152 条归档可回查
  - audit_logs 99.6% 噪音 → 仅 4 条真审计；operation_log 1074 条作为 observability 入口
- **未尽事项（下一阶段候选）：**
  - Dashboard 新增 operation_log 独立页（目前仅存不展示）
  - 审计页加"仅显示高风险"默认过滤（防将来 audit_logs 被新噪音污染）
  - 主进程重启流程文档化（或接 supervisord / pm2 管理）

### 2026-04-18 数据质量审查（模式 B）
- **报告：** `docs/superpowers/reviews/2026-04-18-dashboard-data-quality.md`
- **范围：** memories / skills / episodes / audit_logs 四个 MongoDB 集合的数据符合度 + 越位分析
- **结论：** 4 模块全部存在"数据定位错位"——写入端无语义守门
  - memories 47% 越位（lesson 24 + conclusion 11 不在前端 4 类，「对话结论/话题」不是记忆）
  - skills 100% 显示异常（6/6 缺 status 字段 → 全显禁用；2/6 是项目文档不是技能；stats 全 0）
  - episodes >90% 空教训（task 是用户原话流水：「退下吧」「3」「[复盘] 继续」）
  - audit 99.6% 操作日志而非审计（shell_execute 735 条淹没 4 条 credential_store）
- **根因共性：** 写入端无语义守门 + 字段契约缺失 + 统计链路断开 + 枚举多套并存
- **分三批处理：** DA 契约补齐（2h）/ DB 写入端守门（4h）/ DC 历史数据清理（1h）

### 2026-04-18 第三批 Batch DA · 数据契约补齐 · 已完成（subagent-driven）
- **Plan：** `docs/superpowers/plans/2026-04-18-dashboard-data-batch-da.md`
- **Commit 范围：** `123a5d0..0fca5e7` — 6 个 commit（5 主 + 1 fixup）
  - `123a5d0` — T1 skills.source 字段 + 迁移 6 条（learned 3 / system 3）
  - `3808260` — T2 skill_executor 补 record_execution 修 stats 链路
  - `90cb502` — T3 前端三态 UI（草稿/启用/禁用）+ source 徽章 + 迁移 6 条补 status='draft'
  - `f4fc751` — T4 episodes outcome 枚举标准化 + 迁移 7 条（max_turns/model_error/aborted_for_merge → aborted + abort_reason）+ 发现应在 `src/memory/episodic.py::record()` 加参数而非 `agent/core.py` 拼 doc
  - `df33e79` — T5 credential_store/revoke 风险级 medium → high
  - `0fca5e7` — 收尾 fixup：main.py 装配改构造注入 / :title 空值改 null / test_episodic 补 abort_reason 覆盖 / migrate filter 加 ""/None 鲁棒性
- **测试：** 349 passed（原 338 + 11 新增）；全程 TDD；4 个新测试锁死 API 字段契约
- **数据迁移产出：** `scripts/migrate_batch_da.py` 覆盖 3 个迁移函数（idempotent `$exists` filter）
- **运行时生效情况：**
  - 前端 UI ✅ 截图验证：6 个技能显示"草稿"琥珀色（原全"禁用"误导解决）
  - 后端透传（api_skills.source / api_episodes.abort_reason）需 `python -m src.main` 重启才生效
  - 新 record_execution 链路仅对未来工具调用生效，已有 skills.stats 仍为 0（可再加补历史脚本）
- **关键设计抉择：**
  - status 三态（draft/active/disabled）是设计正确，不是数据迁移问题——前端 UI 需要区分显示
  - source 枚举固定 3 值：builtin / learned / system（system 含 `skill_matcher` 等元技能）
  - aborted + abort_reason 方案替代 max_turns/model_error/aborted_for_merge 多值（可扩展）
  - registrar 作为 SkillExecutor 的可选依赖（默认 None），保留测试独立性
- **非阻塞待办（进入 DA follow-up 或 DB 阶段）：**
  - T3 视觉撞色：channel=telegram(蓝)/lark(紫) 与 source=builtin(蓝)/learned(紫) 撞色，需改 source 色系
  - Batch DB 未动的根因：episode 写入 gate（闲聊过滤）、memories conclusion 写入禁止、audit 拆 operation_log
  - Batch DC 未动的历史污染：memories 11 条对话结论/话题 + 24 条 lesson_* 迁移、episodes 170 条空 lessons 归档、audit 1071 条 tool_execute 迁 operation_log、skills 2 条文档类迁出

### 2026-04-18 第三批 Batch 3A · 契约与渲染层修复 · 已完成（subagent-driven）
- **Plan：** `docs/superpowers/plans/2026-04-18-dashboard-review-batch-3a-fixes.md`
- **Commit 范围：** `72c71b6..ab4c2b2` — 5 个 commit（3 主 + 2 fixup）
  - `72c71b6` — Task 1 dashboard.py：LARK_PREFIX/TELEGRAM_PREFIX 常量化 + audit_logs 保留 _id（P0-4 + P0-6）
  - `7f32115` — Task 2 app.js 初稿：||→?? + 空态兜底（P0-2 + P0-3）
  - `9781c6b` — Task 2 fixup：`data.values` 与 `Array.prototype.values` 冲突修复（**Array.isArray 检查前置**）
  - `e3dafc5` — Task 3 index.html：stats key / audit detail / tbody 嵌套 / 顶栏置灰 / Escape 关弹窗（P0-1/5/7 + P1-1/2）
  - `ab4c2b2` — 5 个 review nit 清理（旧冗余测试删除、audit _id 注释、dead x-if、:title 对称、TestApiStatsTrend shape 契约测试）
- **测试：** 338 passed 全绿；新增 5 个（channel colon × 2 + audit `_id` × 2 + stats/trend shape × 1）；删除 1 个冗余
- **执行方式：** subagent-driven-development，Sonnet implementer（Task 1/2/3）+ Opus reviewer（spec + quality 双阶段）；每 Task 单轮 fix（Task 2 一次修 bug fixup）
- **关键事件：** Task 2 首次实现引入新 bug（`data.values` 在 bare array 上返回 `Array.prototype.values` 迭代器方法，truthy → `||` 短路错误），Opus reviewer 精确诊断后 implementer fixup 纠正
- **运行时验证状态：**
  - 前端（P0-1/2/3/5/7、P1-1/2）：已通过浏览器截图回归确认
  - 后端（P0-4/P0-6）：代码 + 测试已锁定，但 `python -m src.main` 主进程未重启，运行时 `/api/conversations` 仍返回老 channel 逻辑；测试充分覆盖，功能正确性有保障
- **非阻塞待办：**
  - `TELEGRAM_PREFIX` 常量目前未用（Task 1 review minor）；未来做 channel adapter 抽象时会用到
  - Stats card 用 `message_log` 暴露 collection 名给前端，未来可在后端加 `messages` alias 解耦 schema
  - 用户页第二个 `x-for` 无展开项时仍遍历全 identities；规模大再优化
  - 日后后端改静默契约需同步更新前端，新加的 `TestApiStatsTrend` 是契约锁
