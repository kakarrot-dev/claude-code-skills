# PM AI Architect 实施计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 新建 `pm:ai-architect` 子 skill，为 PM 团队增加 AI 产品架构设计能力

**Architecture:** 新建 `skills/pm/ai-architect/` 目录，包含主入口 SKILL.md + 6 个领域分析框架文档。同时修改 pm 主 SKILL.md 新增路由规则。遵循现有 architect 的文件组织模式（SKILL.md + 参考文档按需加载）。

**Tech Stack:** Claude Code Skills（SKILL.md + skill.json），纯 Markdown 文档

**Spec:** `docs/superpowers/specs/2026-03-11-pm-ai-architect-design.md`

---

## Chunk 1: 基础结构 + 主入口

### Task 1: 创建 skill.json

**Files:**
- Create: `skills/pm/ai-architect/skill.json`

- [ ] **Step 1: 创建配置文件**

```json
{
  "name": "pm:ai-architect",
  "description": "从产品视角设计 AI 底层服务架构（上下文工程/RAG/记忆系统/Agent），支持架构设计和架构审查两种模式。由 pm 主入口路由调用。"
}
```

- [ ] **Step 2: Commit**

```bash
git add skills/pm/ai-architect/skill.json
git commit -m "feat(pm): add ai-architect skill.json"
```

---

### Task 2: 创建主入口 SKILL.md

**Files:**
- Create: `skills/pm/ai-architect/SKILL.md`
- Reference: `skills/pm/architect/SKILL.md`（参考现有 architect 的结构和风格）
- Reference: `docs/superpowers/specs/2026-03-11-pm-ai-architect-design.md`（设计文档）

**关键要求：**
- 遵循现有 architect SKILL.md 的风格（启动卡、调度模式、语言风格）
- 纯产品视角，自然语言，适量 emoji
- 两种模式（A: 架构设计 / B: 架构审查）
- 业务场景驱动，按需加载领域框架

- [ ] **Step 1: 编写 SKILL.md**

文件内容应包含以下章节（参考设计文档 §1-§5）：

```
1. frontmatter（name, description, user-invocable: false）
2. 角色定位 — AI 产品架构师，纯产品视角
3. 启动流程 — 独立调用模式 + 主入口调用模式（与 architect 一致）
4. 模式 A: 架构设计工作流 — 5 个 Step（理解业务 → 拆解场景 → 按场景决策 → 整合 → 输出）
5. 模式 B: 架构审查工作流 — 4 个 Step（理解现状 → 对齐目标 → 逐场景审查 → 输出）
6. 领域框架加载规则 — 关键词触发表（来自设计文档附录 A）
7. AI 场景定义指南 — 什么算一个独立 AI 场景（来自设计文档附录 A）
8. 反模式严重度评级 — P0/P1/P2（来自设计文档附录 B）
9. 输出文档模板 — 两种模式的模板（来自设计文档 §5）
10. 文档风格要求 — 自然语言、emoji、不出现代码
11. 汇报规范 — 状态卡 emoji、语言风格（与 PM 主入口一致）
```

**风格参考：** 直接读取 `skills/pm/architect/SKILL.md` 全文，模仿其：
- 启动卡格式（┌──── 框线样式）
- 调用方式说明
- 交互语气（自然、口语化）
- 验收机制

**内容来源：** 设计文档的 §1-§5 + 附录 A/B/C，翻译为 SKILL.md 风格的指令

- [ ] **Step 2: Commit**

```bash
git add skills/pm/ai-architect/SKILL.md
git commit -m "feat(pm): add ai-architect main SKILL.md"
```

---

### Task 3: 修改 PM 主入口添加路由

**Files:**
- Modify: `skills/pm/SKILL.md`

- [ ] **Step 1: 在工作模式部分新增模式 D**

在现有模式 A/B/C 后新增：

```markdown
### 模式 D：AI 架构设计
**适用：** AI 底层服务架构（上下文工程、RAG、Agent、记忆系统等）
**流程：** AI 场景分析 → 架构决策 → 架构设计文档
```

- [ ] **Step 2: 在子技能调度部分新增 ai-architect**

在调度列表中添加：
```
- `pm:ai-architect` - AI 产品架构师
```

- [ ] **Step 3: 在意图判断部分新增路由规则**

添加触发关键词：
- 触发 ai-architect：上下文设计、Prompt 架构、RAG、知识库检索、记忆系统、Agent 设计、Tool Calling、模型选型、AI 架构审查、幻觉防控…
- 混合需求：先调 architect 再调 ai-architect

- [ ] **Step 4: 在状态卡 Emoji 部分新增**

```
- 🧠 AI 架构师
```

- [ ] **Step 5: Commit**

```bash
git add skills/pm/SKILL.md
git commit -m "feat(pm): add ai-architect routing in main SKILL.md"
```

---

## Chunk 2: 领域框架文档（前 3 个）

### Task 4: 上下文工程框架

**Files:**
- Create: `skills/pm/ai-architect/frameworks/context-engineering.md`
- Reference: `docs/superpowers/specs/2026-03-11-pm-ai-architect-design.md` §4.1

- [ ] **Step 1: 编写框架文档**

按设计文档的统一结构编写，内容覆盖：
- 适用场景
- 分析维度清单（产品视角的关键问题，非技术实现）
  - Prompt 分层架构设计
  - Token 预算分配策略
  - 多轮对话上下文管理
  - Few-shot 示例设计
  - CoT 推理引导
  - 动态上下文注入策略
- 方案选型矩阵（对比表，包含适用场景/优势/劣势/复杂度）
- 设计检查清单
- 反模式警示

**风格要求：**
- 自然语言，化繁为简
- 适量 emoji
- 用表格呈现选型矩阵
- 每个分析维度用**提问形式**引导思考（如"你的 AI 需要记住多少轮对话？"）
- 不出现代码/技术实现细节

- [ ] **Step 2: Commit**

```bash
git add skills/pm/ai-architect/frameworks/context-engineering.md
git commit -m "feat(pm): add context engineering framework"
```

---

### Task 5: RAG 知识库框架

**Files:**
- Create: `skills/pm/ai-architect/frameworks/rag-architecture.md`
- Reference: `docs/superpowers/specs/2026-03-11-pm-ai-architect-design.md` §4.2

- [ ] **Step 1: 编写框架文档**

同 Task 4 的结构和风格要求，内容覆盖：
- 适用场景
- 分析维度清单
  - 数据源盘点与更新频率
  - 分块粒度与策略
  - Embedding 方向选型
  - 检索策略（语义/关键词/混合）
  - 重排序需求
  - 知识库运营（谁更新、怎么更新、质量保证）
- 方案选型矩阵
- 设计检查清单
- 反模式警示

- [ ] **Step 2: Commit**

```bash
git add skills/pm/ai-architect/frameworks/rag-architecture.md
git commit -m "feat(pm): add RAG architecture framework"
```

---

### Task 6: 记忆系统框架

**Files:**
- Create: `skills/pm/ai-architect/frameworks/memory-system.md`
- Reference: `docs/superpowers/specs/2026-03-11-pm-ai-architect-design.md` §4.3

- [ ] **Step 1: 编写框架文档**

同 Task 4 的结构和风格要求，内容覆盖：
- 适用场景
- 分析维度清单
  - 记忆分层（工作记忆/短期/长期）
  - 每层存什么信息
  - 写入触发条件
  - 检索时机
  - 更新与淘汰策略
  - 用户隐私边界
- 方案选型矩阵
- 设计检查清单
- 反模式警示

- [ ] **Step 2: Commit**

```bash
git add skills/pm/ai-architect/frameworks/memory-system.md
git commit -m "feat(pm): add memory system framework"
```

---

## Chunk 3: 领域框架文档（后 3 个）

### Task 7: Agent 系统框架

**Files:**
- Create: `skills/pm/ai-architect/frameworks/agent-design.md`
- Reference: `docs/superpowers/specs/2026-03-11-pm-ai-architect-design.md` §4.4

- [ ] **Step 1: 编写框架文档**

同 Task 4 的结构和风格要求，内容覆盖：
- 适用场景
- 分析维度清单
  - Agent 职责边界
  - Tool 能力清单与权限设计
  - 单 Agent vs 多 Agent 决策
  - 编排模式（顺序/并行/条件路由）
  - 循环控制与终止条件
  - 失败恢复策略
  - 人机协作节点
- 方案选型矩阵
- 设计检查清单
- 反模式警示

- [ ] **Step 2: Commit**

```bash
git add skills/pm/ai-architect/frameworks/agent-design.md
git commit -m "feat(pm): add agent design framework"
```

---

### Task 8: 输出质量管理框架

**Files:**
- Create: `skills/pm/ai-architect/frameworks/output-quality.md`
- Reference: `docs/superpowers/specs/2026-03-11-pm-ai-architect-design.md` §4.5

- [ ] **Step 1: 编写框架文档**

同 Task 4 的结构和风格要求，内容覆盖：
- 适用场景
- 分析维度清单
  - 输出格式约束方案
  - 幻觉防控策略
  - 内容安全过滤
  - 多语言质量一致性
  - 质量评测指标与方法
- 方案选型矩阵
- 设计检查清单
- 反模式警示

- [ ] **Step 2: Commit**

```bash
git add skills/pm/ai-architect/frameworks/output-quality.md
git commit -m "feat(pm): add output quality framework"
```

---

### Task 9: 成本与性能框架

**Files:**
- Create: `skills/pm/ai-architect/frameworks/cost-performance.md`
- Reference: `docs/superpowers/specs/2026-03-11-pm-ai-architect-design.md` §4.6

- [ ] **Step 1: 编写框架文档**

同 Task 4 的结构和风格要求，内容覆盖：
- 适用场景
- 分析维度清单
  - 模型分级策略
  - 缓存层设计
  - 批处理 vs 实时的取舍
  - Token 消耗监控与预算
  - 延迟预算
  - 降级策略
- 方案选型矩阵
- 设计检查清单
- 反模式警示

- [ ] **Step 2: Commit**

```bash
git add skills/pm/ai-architect/frameworks/cost-performance.md
git commit -m "feat(pm): add cost and performance framework"
```

---

## Chunk 4: 集成与更新

### Task 10: 更新项目 CLAUDE.md

**Files:**
- Modify: `skills/pm/SKILL.md`（如 Task 3 中有遗漏的集成项）
- Modify: `.claude/CLAUDE.md`

- [ ] **Step 1: 在 CLAUDE.md 的 PM skill 描述中新增 ai-architect**

在 PM 的子角色列表中添加：
```
- `pm:ai-architect` - AI 产品架构师
```

- [ ] **Step 2: Commit**

```bash
git add .claude/CLAUDE.md
git commit -m "docs: add ai-architect to PM skill description in CLAUDE.md"
```

---

### Task 11: 验证和功能测试

- [ ] **Step 1: 验证文件结构完整**

```bash
ls -la skills/pm/ai-architect/
ls -la skills/pm/ai-architect/frameworks/
```

预期输出：
```
skill.json
SKILL.md
frameworks/
  context-engineering.md
  rag-architecture.md
  memory-system.md
  agent-design.md
  output-quality.md
  cost-performance.md
```

- [ ] **Step 2: 验证 skill.json 格式正确**

```bash
cat skills/pm/ai-architect/skill.json | python3 -m json.tool
```

预期：JSON 解析成功

- [ ] **Step 3: 验证 SKILL.md 的 frontmatter**

检查 SKILL.md 开头包含正确的 frontmatter：
```yaml
---
name: pm:ai-architect
description: ...
user-invocable: false
---
```

- [ ] **Step 4: 验证 PM 主入口路由更新**

检查 `skills/pm/SKILL.md` 包含：
- 模式 D 定义
- ai-architect 子技能调度
- 意图路由关键词

- [ ] **Step 5: 最终 Commit（如有修复）**

```bash
git add -A
git commit -m "fix(pm): address integration issues from verification"
```
