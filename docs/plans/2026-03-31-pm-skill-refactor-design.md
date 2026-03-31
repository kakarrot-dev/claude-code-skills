# PM Skill 全方位重构设计方案

**日期：** 2026-03-31
**目标：** 借鉴 phuryn/pm-skills 的原子化设计，重构为可组合的 skill 架构

---

## 一、现状分析

### 当前架构

```
pm/
├── SKILL.md              # 主入口（5种模式：A/B/C/D/E）
├── architect/            # 需求架构师
├── ai-architect/         # AI 架构师
├── designer/             # 产品设计师
├── developer/            # 原型工程师
└── progress/             # 项目日报生成器
```

### 核心问题

1. **粗粒度流程** - 模式 A/B/C/D/E 是完整流程，缺少原子能力
2. **不可组合** - 子 skills 强耦合，无法灵活组合
3. **覆盖不足** - 缺少 Discovery、Execution、Strategy 层

### 独特优势（保留）

1. ✅ 记忆系统（项目配置 + 决策记录）
2. ✅ 验收机制（每步验收 + 返工支持）
3. ✅ AI 架构模式（专门处理 AI 产品）
4. ✅ 项目日报（自动生成进度报告）

---

## 二、新架构设计

### 架构原则

1. **原子化** - 每个 skill 只做一件事
2. **可组合** - skills 可以灵活组合成 workflows
3. **向后兼容** - 保留模式 A/B/C/D/E 作为快捷入口
4. **渐进增强** - 分阶段实现，不影响现有功能

### 目录结构

```
pm/
├── SKILL.md                          # 主入口（保留模式 A/B/C/D/E）
│
├── discovery/                        # 产品发现层（新增）
│   ├── customer-interview/
│   │   └── SKILL.md                 # pm:customer-interview
│   ├── assumption-testing/
│   │   └── SKILL.md                 # pm:assumption-testing
│   ├── feature-analysis/
│   │   └── SKILL.md                 # pm:feature-analysis
│   └── ost-builder/
│       └── SKILL.md                 # pm:ost-builder (机会解决方案树)
│
├── strategy/                         # 战略层（新增）
│   ├── vision-builder/
│   │   └── SKILL.md                 # pm:vision-builder
│   ├── business-model/
│   │   └── SKILL.md                 # pm:business-model
│   └── competitive-analysis/
│       └── SKILL.md                 # pm:competitive-analysis
│
├── execution/                        # 执行层（新增）
│   ├── prd-generator/
│   │   └── SKILL.md                 # pm:prd-generator
│   ├── okr-planner/
│   │   └── SKILL.md                 # pm:okr-planner
│   ├── user-story-writer/
│   │   └── SKILL.md                 # pm:user-story-writer
│   └── sprint-planner/
│       └── SKILL.md                 # pm:sprint-planner
│
├── design/                           # 设计层（重构现有）
│   ├── requirements/
│   │   └── SKILL.md                 # pm:requirements (原 architect)
│   ├── ai-architecture/
│   │   └── SKILL.md                 # pm:ai-architecture (原 ai-architect)
│   ├── ui-design/
│   │   └── SKILL.md                 # pm:ui-design (原 designer)
│   └── prototype/
│       └── SKILL.md                 # pm:prototype (原 developer)
│
├── analysis/                         # 分析层（重构现有）
│   ├── product-review/
│   │   └── SKILL.md                 # pm:product-review (原模式 B)
│   └── progress-report/
│       └── SKILL.md                 # pm:progress-report (原 progress)
│
├── memory/                           # 记忆系统（保持）
│   ├── global/
│   └── projects/
│
└── references/                       # 参考文档（保持）
    ├── pm-详细指南.md
    └── completeness-framework.md
```

---

## 三、Skills 清单

### Discovery 层（产品发现）

| Skill | 描述 | 优先级 |
|-------|------|--------|
| `pm:customer-interview` | 生成用户访谈脚本（JTBD 框架） | P0 |
| `pm:assumption-testing` | 识别风险假设 + 设计验证实验 | P0 |
| `pm:feature-analysis` | 分析功能请求，按主题/影响/工作量分类 | P1 |
| `pm:ost-builder` | 构建机会解决方案树（Teresa Torres OST） | P1 |

### Strategy 层（战略规划）

| Skill | 描述 | 优先级 |
|-------|------|--------|
| `pm:vision-builder` | 产品愿景和定位 | P2 |
| `pm:business-model` | 商业模式画布 | P2 |
| `pm:competitive-analysis` | 竞品分析矩阵 | P1 |

### Execution 层（执行工具）

| Skill | 描述 | 优先级 |
|-------|------|--------|
| `pm:prd-generator` | 从需求文档生成标准 PRD | P0 |
| `pm:okr-planner` | 从产品目标生成 OKRs | P1 |
| `pm:user-story-writer` | 生成 User Story / Job Story | P0 |
| `pm:sprint-planner` | Sprint 计划和任务拆解 | P1 |

### Design 层（设计）

| Skill | 描述 | 优先级 |
|-------|------|--------|
| `pm:requirements` | 需求分析和架构（原 architect） | 已有 |
| `pm:ai-architecture` | AI 架构设计（原 ai-architect） | 已有 |
| `pm:ui-design` | 界面和交互设计（原 designer） | 已有 |
| `pm:prototype` | 原型开发（原 developer） | 已有 |

### Analysis 层（分析）

| Skill | 描述 | 优先级 |
|-------|------|--------|
| `pm:product-review` | 产品审查（原模式 B） | 已有 |
| `pm:progress-report` | 项目日报（原 progress） | 已有 |

---

## 四、主入口重构

### 保留模式作为快捷入口

```markdown
## 工作模式

### 模式 A：需求驱动
调用链：pm:requirements → pm:ui-design → pm:prototype

### 模式 B：产品审查
调用链：pm:product-review

### 模式 C：快速执行
调用链：pm:prototype（跳过需求和设计）

### 模式 D：AI 架构设计
调用链：pm:ai-architecture

### 模式 E：项目日报
调用链：pm:progress-report
```

### 新增 Workflows

```markdown
### Workflow: 产品发现
pm:customer-interview → pm:assumption-testing → pm:ost-builder

### Workflow: 功能开发
pm:feature-analysis → pm:requirements → pm:prd-generator → pm:user-story-writer

### Workflow: OKR 规划
pm:vision-builder → pm:okr-planner → pm:sprint-planner
```

---

## 五、实施计划

### Phase 1: 基础重构（P0）

1. ✅ 分析现有结构
2. ✅ 设计新架构
3. 重构主入口 SKILL.md
4. 迁移现有子 skills 到新目录
5. 创建 P0 优先级的新 skills：
   - `pm:customer-interview`
   - `pm:assumption-testing`
   - `pm:prd-generator`
   - `pm:user-story-writer`

### Phase 2: 执行层补充（P1）

6. 创建 P1 优先级的 execution skills：
   - `pm:okr-planner`
   - `pm:sprint-planner`
   - `pm:competitive-analysis`
   - `pm:feature-analysis`

### Phase 3: 战略层扩展（P2）

7. 创建 strategy 层 skills：
   - `pm:vision-builder`
   - `pm:business-model`

### Phase 4: 验证和优化

8. 更新记忆系统适配新架构
9. 运行 `make validate` 验证格式
10. 测试主要工作流
11. 更新 README.md

---

## 六、向后兼容策略

1. **保留原有调用方式** - `/pm` 主入口和模式 A/B/C/D/E 继续工作
2. **渐进式迁移** - 新 skills 逐步替换底层实现
3. **文档路径不变** - 输出文档路径保持现有规则
4. **记忆系统兼容** - 项目配置格式不变

---

## 七、关键设计决策

| 决策点 | 选择 | 理由 |
|--------|------|------|
| 目录组织 | 按层级分类（discovery/strategy/execution） | 清晰的职责边界，易于扩展 |
| 命名规范 | `pm:layer-name` 格式 | 保持一致性，避免冲突 |
| 主入口角色 | 保留为 orchestrator | 向后兼容，降低学习成本 |
| 原子 skills | 单一职责 | 可组合性，灵活性 |
| 记忆系统 | 保持不变 | 独特优势，不需要改动 |

---

**下一步：** 开始实施 Phase 1
