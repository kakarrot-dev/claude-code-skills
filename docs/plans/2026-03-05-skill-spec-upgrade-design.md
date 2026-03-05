# Skill 规范升级设计文档

> 日期：2026-03-05
> 状态：已确认

## 概述

对项目内全部 9 个 skill（含 ~20 个子 skill）进行规范升级，对齐最新 Claude Code Skill 规范（2026），提高 skill 发现效率、降低 token 消耗、改善运行性能。

## 背景

### 审查发现的共性问题

| # | 问题 | 影响范围 | 严重度 |
|---|------|---------|--------|
| P1 | `skill.json` 已废弃，需删除 | 全部 ~25 个文件 | 高 |
| P2 | description 不符合规范（缺第三人称、缺"何时使用"） | 几乎所有 skill | 高 |
| P3 | 子 skill 缺少 `user-invocable: false` | ~20 个子 skill | 高 |
| P4 | SKILL.md 超长需拆分（渐进式披露） | video-prompt-generator(1278行)、figma-capture(521行)、pm:architect(462行) | 中 |
| P5 | 缺少 `allowed-tools` / `context: fork` 等新字段 | 全部 skill | 中 |

### 最新规范要点

- `skill.json` 已废弃，所有配置通过 SKILL.md YAML frontmatter 定义
- frontmatter 支持字段：name, description, disable-model-invocation, user-invocable, allowed-tools, context, agent, model, argument-hint, hooks
- description 必须第三人称，包含"做什么"+"何时使用"
- SKILL.md 正文 ≤ 500 行，超长内容拆分到独立文件（渐进式披露）
- 子 skill 应标记 `user-invocable: false`

## 设计方案

### 1. 删除 skill.json + frontmatter 迁移

删除所有 `skill.json` 文件，将 name 和 description 保留在 SKILL.md frontmatter 中。

**需删除的文件清单（~25个）：**

| Skill 团队 | 需删除数量 |
|-----------|-----------|
| image-prompt-generator | 1 |
| video-prompt-generator | 1 |
| pm | 4（主 + architect/designer/developer） |
| douyin-content-analyzer | 1 |
| obsidian-knowledge-writer | 1 |
| obsidian-markdown-formatter | 4（主 + analyze/format/archive） |
| xiaohongshu-replicator | 6（主 + plan/copy/generate/review/cover） |
| style-dna-builder | 6（主 + scan/analyze-visual/analyze-items/analyze-aesthetics/cluster） |
| demo-doc-generator | 5（主 + capture/figma-capture/product-spec/user-guide） |

**frontmatter 统一格式：**

```yaml
---
name: skill-name
description: 中文描述，第三人称，包含"做什么"+"何时使用"
user-invocable: true/false
---
```

### 2. description 重写规则

- 第三人称："对...执行" / "从...生成" / "分析...并输出"
- 包含"何时使用"：末尾加 "当...时使用" 或 "适用于..."
- 保留中文（中文对话触发率更高）
- 长度 ≤ 200 字符

### 3. 子 skill 标记 `user-invocable: false`

所有通过主入口路由调用的子 skill 统一添加：

| 团队 | 子 skill 列表 | 数量 |
|------|-------------|------|
| pm | architect, designer, developer | 3 |
| obsidian-markdown-formatter | analyze, format, archive | 3 |
| xiaohongshu-replicator | plan, copy, generate, review, cover | 5 |
| style-dna-builder | scan, analyze-visual, analyze-items, analyze-aesthetics, cluster | 5 |
| demo-doc-generator | capture, figma-capture, product-spec, user-guide | 4 |
| **总计** | | **20** |

### 4. 新 frontmatter 字段策略

采取保守策略，只在明确有收益的场景添加：

| 字段 | 决策 | 理由 |
|------|------|------|
| `allowed-tools` | 暂不添加 | 避免限制灵活性 |
| `context: fork` | 暂不添加 | 会改变调用机制，需单独验证 |
| `argument-hint` | 暂不添加 | 非性能关键项 |

### 5. 超长 SKILL.md 拆分方案

#### 5.1 video-prompt-generator/SKILL.md（1278 行 → ≤450 行）

核心工作流留主文件，参考手册拆到独立文件：

| 拆出内容 | 目标文件 | 预估行数 |
|---------|---------|---------|
| 真实感三重系统（Realism Trinity） | `realism-system.md` | ~150 |
| 电影美学研究框架 | `film-aesthetics.md` | ~120 |
| 运动物理框架 | `motion-physics.md` | ~100 |
| 人物一致性工作流 | `character-consistency.md` | ~80 |
| 时间补偿机制 | `time-compensation.md` | ~60 |
| 平台特性对比表 | `platform-reference.md` | ~80 |

SKILL.md 保留：启动流程 → 平台选择 → 图片分析 → 8 阶段工作流骨架 → 输出格式

#### 5.2 demo-doc-generator/figma-capture/SKILL.md（521 行 → ≤350 行）

| 拆出内容 | 目标文件 | 预估行数 |
|---------|---------|---------|
| inputMeta 推断规则表 + 增量检测逻辑 | `incremental-detection.md` | ~100 |
| Phase D-F 详细规范（本地图片模式） | `local-image-mode.md` | ~80 |

#### 5.3 pm/brainstorming-and-audit/SKILL.md（462 行 → ≤300 行）

| 拆出内容 | 目标文件 | 预估行数 |
|---------|---------|---------|
| 产品完整度分析框架（详细维度表） | `completeness-framework.md` | ~100 |
| 文档模板（需求架构文档/审查报告） | `document-templates.md` | ~80 |

**引用方式**：在 SKILL.md 中使用标准 Markdown 链接，保持一级深度。

## 实施范围

### In Scope

| 类别 | 具体内容 | 涉及文件数 |
|------|---------|-----------|
| 删除 skill.json | 全部 9 个团队 | ~25 个文件删除 |
| description 重写 | 全部主 skill + 子 skill | ~29 个 SKILL.md |
| 子 skill 加 `user-invocable: false` | 5 个团队共 20 个子 skill | 20 个 SKILL.md |
| 拆分超长 SKILL.md | 3 个文件 | 3 个主文件 + ~12 个新参考文件 |

### Out of Scope

| 排除内容 | 理由 |
|---------|------|
| `context: fork` 添加 | 改变运行机制，需单独验证 |
| `allowed-tools` 添加 | 需逐个 skill 测试工具依赖 |
| `argument-hint` 添加 | 非性能关键项 |
| description 英文化 | 中文场景触发率更高 |
| SKILL.md 正文内容改写 | 本次只做结构调整，不改业务逻辑 |
| skill 命名变更 | 会破坏现有引用链 |

## 验收标准

1. 项目中不存在任何 `skill.json` 文件
2. 所有 SKILL.md 都有规范的 YAML frontmatter（name + description）
3. 所有 20 个子 skill 有 `user-invocable: false`
4. 所有 SKILL.md ≤ 500 行
5. 拆分出的参考文件从 SKILL.md 以一级链接引用
6. 所有 skill 仍可正常通过 `/skill-name` 调用（功能不变）

## 风险与缓解

| 风险 | 缓解措施 |
|------|---------|
| 删除 skill.json 后 skill 无法被发现 | 确认 SKILL.md frontmatter 已包含 name+description |
| 拆分后 Claude 不加载参考文件 | 在 SKILL.md 中用显式链接 + 说明何时需要读取 |
| description 重写后触发率变化 | 保留关键词密度，保持中文 |
