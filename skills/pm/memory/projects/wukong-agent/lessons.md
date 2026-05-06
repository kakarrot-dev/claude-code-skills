# wukong-agent 项目经验教训

> 记录 wukong-agent 项目开发过程中的经验教训。

## 产品设计教训

### 数据集合的语义必须有"写入守门"（2026-04-18 来自数据治理审查）
- **现象**：4 个 MongoDB 集合全部存在数据定位错位：memories 47% 越位（会话切片当记忆）、skills 100% 显示异常、episodes >90% 空教训流水化、audit_logs 99.6% 是操作日志
- **共性**：写入端无语义守门，"easier to append than to decide"，前端过滤器清洗不了
- **防治**：
  1. 每个集合必须有"哪些数据不应被写入"的显式规则（白名单 category / gate 函数 / 分层集合）
  2. 新集合创建前先定义"什么不进来"，再讨论"什么进来"
  3. 类似 `_VALID_CATEGORIES` 的枚举白名单应该放在写入路径最内层（memory_extractor 而非 API 层）
  4. audit / operation_log 分层：审计只记高风险，流水走另一集合
  5. 写入路径的"影子分类"（session_manager.py 单方面发明的 conclusion 类）是最隐蔽的污染源，定期 grep 找"不在 LLM prompt 里声明"的 category 值

## 技术实现教训

### 静默型失败比报错更危险（2026-04-18 发现，来自 Dashboard 审查）
- **现象**：审计页 detail→`-`、概览消息数→`0`、审计列表 1075 条→渲染 1 条；这三类 bug 都不抛错，页面「看起来正常」但数据全假。
- **根因共通点**：前后端字段名/key 错位，任一端改了没同步。
- **防治**：
  1. 涉及前端直接渲染的 API，单测必须断言**字段键名**而不仅断言字段数量/类型
  2. Mongo `projection` 和前端 `:key` 必须一起评审——剥 `_id` 时要换一个稳定 key
  3. 契约变更时用「前端 fetch 的 JSON.stringify → 后端测试断言」同一份 sample 驱动两端

### Alpine keyed `x-for` 与 projection 耦合风险
- `:key="item._id"` 是最常见写法，但它要求后端 projection 保留 `_id`
- 当 `_id` 丢失时 Alpine 静默去重，不报错，极难排查
- **规则**：列表 API 默认必须返回唯一 ID 字段（哪怕 projection 排除其他），或前端用业务复合键

### `a || b ?? fallback` 的 falsy 陷阱（2026-04-18）
- 图表值 `d.count || d.value` 在 `d.count === 0` 时返回 `d.value`，混淆"零"与"缺失"
- **规则**：只要字段可能合法取 `0 / '' / false`，永远用 `??` 而非 `||`

### `Array.prototype.values` 陷阱（2026-04-18 DA Task 2 回归）
- `data.values || fallback` 当 data 是 bare array 时，`data.values` 是 `Array.prototype.values`（迭代器方法，truthy），短路失效
- **规则**：`Array.isArray(data)` 检查必须在 `data.values` 访问之前，不能反向依赖
- 写后端响应契约测试，锁定 response shape（bare array vs `{items, total}`）防止前端吃坑

### HTML `<tbody>` 禁止嵌套（2026-04-18 用户页 bug）
- `<template x-for>` 内套 `<template x-if>` 再套 `<tbody>` 会导致浏览器 parse error、布局彻底错乱
- 同一 `x-for` 要渲染多个兄弟 `<tr>`（主行 + 展开行）时，直接两个 `<tr>` 并列，不要包 tbody/fragment 结构

### 静默污染源常隐藏在非显眼文件（2026-04-18 DB T3 发现）
- 本次「对话结论_」/「对话话题_」越位写入源在 `src/runtime/session_manager.py` 的 `_extract_key_points`（不是 agent/core.py，前期调研漏了）
- 规则：排查数据污染时 grep 时用「前缀字符串」（如 `对话结论_`）而非「功能关键字」（如 `extract_memory`），前者命中更直接

### 统计链路需要在写入点同步更新（2026-04-18 DA T2 经验）
- `skills.stats.total_count` 永远 0：有 `record_execution` 方法但 `skill_executor` 只记 audit 没调它
- 规则：跨模块的计数器要么走事件总线订阅，要么在工具执行 wrapper 里同步 `$inc`；两者缺一的链路会静默失效

## 流程协作教训

### subagent 主动识别更合适的抽象层是加分项（2026-04-18 DA T4 经验）
- Plan 说"改 agent/core.py 写入点"，但 implementer 识别出 `episodic.record()` 才是应收口的抽象层，主动在那里加 `abort_reason` 参数
- 这比机械照抄 plan 更好。保留 reviewer 的决策权，但 implementer 的"看见更好路径"应该被采纳

### 数据迁移必须 idempotent + 保留原数据（2026-04-18 DC T4 经验）
- 删 memories 前用 `$regex` 过滤 key 前缀精确；episodes 不真删而是迁到 `episodes_archive`；audit_logs 迁 operation_log 后才删
- 规则：任何 migrate 脚本都要有 `--dry-run` 预览 + `--apply` 执行分离；销毁性操作前先做 copy 备份

### 枚举值必须单一真相源（2026-04-18 来自全面审查 P0-A）
- **现象**：Batch DB T3 把 `memory_extractor._VALID_CATEGORIES` 的 conclusion 移除了，session_manager 的越位代码也删了，但 `src/conversation/prompt_builder.py:158,179` 仍然告诉 LLM 用 `conclusion` 分类 → LLM 按 prompt 生成的 `<<MEMORY:conclusion:...>>` 在 extractor 阶段被静默丢弃
- **共性**：改写入守门时忘记同步 prompt 引导；数据层"禁用"了，但对话层"推荐"仍在
- **防治**：
  1. 枚举字段（category / role / status / channel / outcome）必须在 prompt / 写入端 / 前端 / 测试四处单一真相源
  2. 改动枚举时做跨层 grep：`grep -rn "<关键词>" src/ docs/`（不只 src，还要扫 prompt 模板和文档）
  3. 加契约测试：prompt 里引导的 category 枚举必须是 `_VALID_CATEGORIES` 的子集（单元测试断言）
  4. 下次审查时把 prompt_builder 和 extractor 当作一个联体组件看待，不是两个独立模块

### 新建 MongoDB 集合的 5 项 checklist（2026-04-18 来自全面审查 P0-B）
- **现象**：Batch DB T2 新建了 `operation_log` 集合并迁入 1074 条，但 `src/db/collections.py` 没给它注册 index 和 TTL；而同期的 `audit_logs` 有 90 天 TTL + 完整索引
- **共性**：新建集合时只想着"迁数据"，没走完完整上线流程
- **防治**：新建 MongoDB 集合必须走 5 项 checklist，缺一不可：
  1. **schema**：字段定义（含 required / optional）
  2. **index**：至少一个查询索引（典型如 `{user_id, created_at}` 或 `{status, created_at}`）
  3. **TTL**：数据生命周期（流水类 30 天 / 审计类 90 天 / 归档类永久）
  4. **Dashboard 端点**：至少可查 count 和 sample；如重要还要做独立页
  5. **迁移/备份**：idempotent 迁移脚本 + 迁移前备份原数据
- **参考模板**：`src/db/collections.py:140-184` audit_logs / active_tasks / message_log 三组都是完整范本

### subagent 判定矛盾时主审必须亲自核对证据（2026-04-18 来自全面审查流程）
- **现象**：派 4 个 Explore subagent 分域审查，其中 agent1（架构）和 agent2（通道）对 P0-E 图片聚合丢图的判定完全相反 — agent1 说"未修"，agent2 说"已修"。亲自读 `src/runtime/person_handler.py:46-51` 后确认 agent1 对：合并逻辑仍是 `if key not in trigger.metadata` 单 key，不是累积列表
- **原因**：subagent 看的代码上下文不同，agent2 只看了 gateway 层的 metadata 注入（确实把图塞进 metadata 了），没追踪到 person_handler 合并时会覆盖；agent1 追到了最终的合并逻辑
- **防治**：
  1. subagent 交叉判定不一致的结论，**主审必须亲自读关键 file_path:line** 再下结论，不要看哪个"看起来更详细"就采信
  2. 设计 subagent prompt 时，对模糊判定点（如"聚合逻辑是否正确"）要求输出"每一步的数据流"而非结论
  3. 主审保留否决权 — agent 做侦察，主审做结案

### subagent 的进程状态判断不可信（2026-04-18 来自全面审查流程）
- **现象**：agent4 通过某种方式判定"无 `python -m src.main` 活跃进程"，但实际 `logs/startup3.log` 显示 04-18 15:30 已重启且还在 tail 新日志
- **原因**：subagent 没调用 `ps aux | grep` 或用了错误的查找方式
- **防治**：运行时状态（进程 / 数据库连接 / 服务健康）主审必须亲自 `ps` + `tail logs/`，不信 subagent 的远程判断

### 运维脚本必须在真实环境跑一遍（2026-04-20 Batch 4A runtime 发现）
- **现象**：Task 3 写的 `scripts/restart.sh` plan 过 + spec review ✅ + code quality review ✅，但首次 runtime 跑就两处失败：
  1. `nohup python -m src.main` 启动失败（项目用 `.venv/bin/python`，系统 PATH 没有 `python`）
  2. `pgrep -f "python -m src.main"` 漏杀旧进程（cmdline 实际是 `/opt/homebrew/.../Python.app/.../Python -m src.main`，大写 P 且无 "python" 字面）
- **共性**：纯 static review（spec / 代码可读性）无法预测运行时环境差异；shell 脚本的匹配模式 / 路径查找 / 权限 / 信号处理，每一项都需要实测
- **防治**：
  1. 任何涉及进程管理 / 路径探测 / 外部命令调用的 shell 脚本，plan 必须强制要求"implementer 必须真实执行一遍"作为完成标准
  2. Python 解释器查找顺序：venv → python3 → python，三级 fallback 成标准范式
  3. pgrep 匹配 `python -m src.main` 改 `-m src.main`，跨 Python 发行版稳定
  4. 写了重启脚本后第一件事是跑一遍，看它真能杀旧启新；不是发布了再等下次用时发现 bug

---

*创建：2026-04-17*
*最后更新：2026-04-20（Batch 4A runtime 教训 +1 条）*
