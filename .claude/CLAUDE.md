# Skillsets 项目

这是一个 Claude Code Skills 开发仓库，用于创建、管理和测试自定义 Claude skills。

## 项目概述

本项目采用系统化的方法开发 Claude skills，遵循设计→实现→测试→部署的完整工作流。

### 当前 Skills

**1. image-prompt-generator** (`/image-prompt-generator`)
- 摄影级图片提示词生成器
- 支持多参考图智能分析
- 生成适合 Gemini Image 的双语提示词

**2. pm** (`/pm`)
- AI 产品经理 Skill 团队
- 包含 4 个协作子 skills：
  - `pm:brainstorming-and-audit` - 需求分析与功能审查
  - `pm:solution-designer` - 方案设计师
  - `pm:documentation-manager` - 文档管理器
  - `pm:prototype-developer` - 原型开发器

## 目录结构

```
skillsets/
├── CLAUDE.md                    # 项目说明（本文件）
├── .gitignore                   # Git 忽略规则
├── skills/                      # Skills 实现目录
│   ├── image-prompt-generator/
│   │   ├── skill.json          # Skill 配置
│   │   └── SKILL.md            # Skill 提示词
│   └── pm/                     # PM Skill 团队
│       ├── skill.json
│       ├── SKILL.md
│       ├── brainstorming-and-audit/
│       ├── solution-designer/
│       ├── documentation-manager/
│       └── prototype-developer/
└── docs/                        # 文档目录
    └── plans/                   # 设计文档
        ├── YYYY-MM-DD-{skill-name}-design.md
        └── ...
```

## Skill 开发流程

### 1. 设计阶段

在开始编码前，**必须**先创建设计文档：

```bash
# 创建设计文档
docs/plans/YYYY-MM-DD-{skill-name}-design.md
```

**设计文档应包含：**
- 概述和目标
- 核心需求（功能需求、质量需求）
- 使用场景和示例
- 交互流程设计
- 输入输出格式
- 技术方案和架构
- 测试计划

**重要：** 设计文档需要经过评审和确认后再进入实现阶段。

### 2. 实现阶段

#### 创建 Skill 结构

```bash
# 单一 skill
skills/{skill-name}/
├── skill.json          # 配置文件（name, description）
└── SKILL.md            # Skill 提示词（完整的行为定义）

# Skill 团队（多个协作 skills）
skills/{team-name}/
├── skill.json          # 主入口配置
├── SKILL.md           # 主入口提示词
├── {sub-skill-1}/
│   ├── skill.json
│   └── SKILL.md
└── {sub-skill-2}/
    ├── skill.json
    └── SKILL.md
```

#### skill.json 规范

```json
{
  "name": "skill-name",
  "description": "简短的一句话描述（会显示在 skill 列表中）"
}
```

**命名规范：**
- 单一 skill: `skill-name`
- Skill 团队: `team-name` (主入口) + `team-name:sub-skill` (子 skill)
- 使用小写字母和连字符
- 描述应该清晰说明 skill 的用途和触发场景

#### SKILL.md 编写指南

**SKILL.md 是 skill 的核心**，包含完整的提示词和行为定义。

**必需内容：**
1. **概述** - 简要说明 skill 的目的和职责
2. **启动流程** - 用户调用后的第一步交互
3. **工作流程** - 详细的执行步骤和逻辑
4. **输入输出** - 期望的输入格式和输出格式
5. **示例** - 典型的使用场景和对话示例
6. **注意事项** - 特殊规则、限制、错误处理

**最佳实践：**
- 使用清晰的标题层级
- 提供具体的示例和模板
- 明确说明用户交互点
- 定义清晰的成功标准
- 包含错误处理指南

### 3. 测试阶段

**测试驱动开发（TDD）：**

在实现 skill 后，必须进行测试验证：

1. **功能测试** - 验证核心功能是否按预期工作
2. **交互测试** - 测试用户对话流程是否流畅
3. **边界测试** - 测试异常输入和边界情况
4. **集成测试** - 如果是 skill 团队，测试协作流程

**测试方法：**
```bash
# 在 Claude Code 中调用 skill
/skill-name

# 或使用完整路径测试
/team-name:sub-skill
```

**验证清单：**
- [ ] Skill 能正确启动
- [ ] 交互流程符合设计
- [ ] 输出格式正确
- [ ] 错误处理得当
- [ ] 用户体验流畅

### 4. 部署阶段

测试通过后，提交代码：

```bash
# 提交新 skill
git add skills/{skill-name}/
git commit -m "feat: add {skill-name} skill"

# 提交 skill 更新
git add skills/{skill-name}/
git commit -m "feat: update {skill-name} - {具体改动}"
```

## Git 工作流程

### 分支策略

- **main** - 稳定版本，已测试通过的 skills
- **feature/** - 功能开发分支

### 提交规范

```bash
# 新增 skill
feat: add {skill-name} skill

# 更新 skill
feat: update {skill-name} - {具体改动}

# 修复 bug
fix: fix {skill-name} {问题描述}

# 文档更新
docs: update {文档名称}

# 重构
refactor: reorganize {skill-name}

# 测试
test: add tests for {skill-name}

# 其他
chore: {描述}
```

### 开发流程

```bash
# 1. 创建功能分支
git checkout -b feature/{skill-name}

# 2. 创建设计文档
# docs/plans/YYYY-MM-DD-{skill-name}-design.md

# 3. 实现 skill
# skills/{skill-name}/skill.json
# skills/{skill-name}/SKILL.md

# 4. 测试验证
# 使用 Claude Code 测试 skill

# 5. 提交代码
git add .
git commit -m "feat: add {skill-name} skill"

# 6. 合并到 main
git checkout main
git merge feature/{skill-name}
```

## 开发规范

### 文件命名

- **Skill 配置**: `skill.json` (小写)
- **Skill 提示词**: `SKILL.md` (大写)
- **设计文档**: `YYYY-MM-DD-{skill-name}-design.md`
- **Skill 目录**: 使用小写字母和连字符

### 代码组织

**单一职责原则**
- 每个 skill 应该有明确的单一职责
- 如果功能过于复杂，考虑拆分为 skill 团队

**命名空间**
- Skill 团队使用命名空间: `team:sub-skill`
- 避免命名冲突

**文档先行**
- 先写设计文档，后写代码
- 设计文档应该详细到可以直接指导实现

### 质量标准

**提示词质量**
- 清晰明确，避免歧义
- 提供具体示例和模板
- 包含完整的错误处理
- 考虑边界情况

**用户体验**
- 交互流程自然流畅
- 及时的反馈和确认
- 清晰的错误提示
- 合理的默认值

**可维护性**
- 良好的文档注释
- 清晰的结构组织
- 易于测试和调试

## 重要注意事项

### ⚠️ 必须遵守

1. **设计先行** - 没有设计文档不要开始实现
2. **测试验证** - 未测试的 skill 不要合并到 main
3. **命名规范** - 严格遵守命名规范，保持一致性
4. **文档完整** - skill.json 和 SKILL.md 必须同时存在

### 💡 最佳实践

1. **迭代开发** - 从最小可用版本开始，逐步完善
2. **用户反馈** - 及时收集和处理用户反馈
3. **版本管理** - 使用 Git 做好版本管理和回滚准备
4. **知识积累** - 将经验和教训记录在文档中

### 🚫 避免事项

1. **避免过度设计** - 不要添加不需要的功能
2. **避免硬编码** - 使用配置和参数而不是硬编码
3. **避免假设** - 明确说明所有前提条件和假设
4. **避免低质量提示词** - 模糊、歧义、不完整的提示词会导致 skill 行为异常

## Skill 团队开发

当多个 skills 需要协作时，使用 skill 团队模式：

### 团队结构

```
skills/{team-name}/
├── skill.json              # 主入口
├── SKILL.md               # 路由逻辑和菜单
├── {sub-skill-1}/
│   ├── skill.json         # name: "team:sub-1"
│   └── SKILL.md
└── {sub-skill-2}/
    ├── skill.json         # name: "team:sub-2"
    └── SKILL.md
```

### 主入口职责

- 提供友好的菜单界面
- 智能路由到对应的子 skill
- 管理协作流程
- 处理上下文传递

### 子 Skill 职责

- 专注单一功能
- 接收明确的输入
- 产生标准化的输出
- 支持独立调用

### 协作模式

```
用户 → 主入口 → 判断意图 → 调用子 skill
                ↓
        完成后询问 → 用户确认 → 调用下一个子 skill
```

## 参考资源

### 现有 Skills 示例

- `skills/image-prompt-generator/` - 单一 skill 示例
- `skills/pm/` - Skill 团队示例

### 设计文档示例

- `docs/plans/2026-02-10-image-prompt-generator-design.md`
- `docs/plans/2026-02-10-pm-skills-team-design.md`

## 获取帮助

遇到问题时：

1. 查看现有 skills 的实现
2. 阅读相关的设计文档
3. 参考 Claude Code 官方文档
4. 在团队内讨论和评审

---

**记住：高质量的 skill 来自于清晰的设计、完整的实现和充分的测试。**
