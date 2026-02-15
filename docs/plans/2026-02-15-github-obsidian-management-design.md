# GitHub + Obsidian 知识库与 Skills 管理架构设计

**设计日期**：2026-02-15
**状态**：已批准
**目标**：建立双轨制管理系统 - Skills 以 GitHub 为主，知识库以 OneDrive 为主

---

## 一、架构概述

### 1.1 核心原则

**双轨制独立管理：**
- Skills 仓库和知识库完全独立
- 各自使用最适合的工具链
- 互不干扰，职责清晰

### 1.2 系统边界

```
┌─────────────────────────────────────────────────┐
│           Skills 仓库 (GitHub)                    │
│  /Users/kakarrot/Developer/skillsets/           │
├─────────────────────────────────────────────────┤
│ ✅ Skill 源代码（skill.md 文件）                  │
│ ✅ 自动化脚本（部署、校验、测试）                  │
│ ✅ 开发文档（如何开发 skill）                     │
│ ✅ 版本控制（Git + GitHub）                      │
│ ✅ CI/CD（自动校验、测试）                       │
│                                                 │
│ ❌ 不包含：文章、笔记、教程、灵感                  │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│         知识库 (OneDrive + Obsidian)             │
│  ~/Library/CloudStorage/OneDrive-个人/知识库/    │
├─────────────────────────────────────────────────┤
│ ✅ 已发布文章（公众号、博客）                      │
│ ✅ 教程和指南（如何使用 Claude Code）             │
│ ✅ 日常笔记、灵感、碎片想法                       │
│ ✅ 学习记录、踩坑记录                            │
│ ✅ 跨设备同步（OneDrive）                        │
│                                                 │
│ ❌ 不包含：Skill 源代码、自动化脚本                │
└─────────────────────────────────────────────────┘
```

---

## 二、Skills 仓库架构

### 2.1 目录结构

```
skillsets/                          # GitHub 仓库根目录
├── .github/
│   └── workflows/
│       ├── skill-test.yml          # CI：skill 格式校验
│       └── deploy.yml              # CD：自动部署到 ~/.claude/skills
│
├── skills/                         # 现有的 skills（保持不变）
│   ├── pm/
│   ├── image-prompt-generator/
│   ├── video-prompt-generator/
│   ├── douyin-content-analyzer/
│   └── obsidian-knowledge-writer/
│
├── scripts/
│   ├── link-skills.sh              # 创建符号链接到 ~/.claude/skills
│   ├── validate-skill.sh           # 校验单个 skill 格式
│   ├── new-skill.sh                # 交互式创建新 skill
│   └── test-skill.sh               # 本地测试 skill
│
├── docs/
│   ├── plans/                      # 设计文档（本文档）
│   ├── development-guide.md        # Skill 开发指南
│   ├── skill-template.md           # Skill 模板
│   └── changelog.md                # 变更记录
│
├── .gitignore
├── README.md
└── Makefile                        # 快捷命令
```

### 2.2 核心功能

**Makefile 快捷命令：**
```makefile
make link          # 创建符号链接到 ~/.claude/skills
make validate      # 校验所有 skills 格式
make new          # 交互式创建新 skill
make test         # 测试 skill
make push         # 推送到 GitHub
```

**GitHub Actions：**
- 每次 push 自动校验 skill 格式
- 检查 skill.md 文件的 frontmatter
- 运行基础的语法检查

### 2.3 保持现有结构

- ✅ Skills 保持在 `skills/` 目录下
- ✅ 符号链接机制 `~/.claude/skills` → `skillsets/skills/xxx` 继续有效
- ✅ 不需要大规模移动文件

---

## 三、知识库架构

### 3.1 目录结构

```
知识库/Claude Code/                 # Obsidian Vault 根目录
├── .obsidian/                      # Obsidian 配置
│   ├── plugins/                    # 插件配置（同步到 OneDrive）
│   ├── themes/                     # 主题（同步到 OneDrive）
│   └── templates.json              # 模板配置
│
├── 00-首页/
│   ├── 仪表盘.md                   # 主入口页面（Dataview 统计）
│   └── 索引.md                     # 文章索引（自动生成）
│
├── 01-文章/                        # 已发布/成型的文章
│   ├── 别再用提示词去 AI 味了.md
│   ├── 我如何用 Claude Code 在3分钟搭建....md
│   └── ... (现有文章保持原样)
│
├── 02-笔记/                        # 日常笔记、灵感
│   ├── 每日笔记/
│   └── 碎片想法/
│
├── 03-教程/                        # 教程、指南类
│   ├── Claude Code SKill 构建指南.md
│   ├── Obsidian + GitHub 管理指南.md
│   └── ...
│
├── 04-模板/
│   ├── 文章模板.md
│   ├── 笔记模板.md
│   └── 教程模板.md
│
├── 05-附件/
│   └── images/                     # 图片资源
│
└── .gitignore                      # 可选：如果想用 Git 备份
```

### 3.2 Obsidian 配置

**必装插件：**
1. **Templater** - 高级模板引擎，支持日期、变量
2. **Dataview** - 数据查询，在仪表盘显示统计
3. **Obsidian Git**（可选）- 本地 Git 版本控制

**推荐插件：**
4. **Tag Wrangler** - 批量管理标签
5. **Calendar** - 日历视图
6. **QuickAdd** - 快速创建笔记

### 3.3 标签体系

```
#文章/已发布
#文章/草稿
#笔记/灵感
#笔记/总结
#教程/claude-code
#教程/obsidian
#教程/skill-开发
#技术/AI
#技术/工作流
```

### 3.4 核心功能

**仪表盘（00-首页/仪表盘.md）：**
- 显示最近更新的文章
- 显示草稿数量
- 按标签统计文章分布
- 快速链接到常用模板

**自动索引：**
- 使用 Dataview 动态查询实现
- 不需要外部脚本生成

---

## 四、工作流设计

### 4.1 日常使用场景

**场景 1：开发新 Skill**
```bash
cd ~/Developer/skillsets
make new                    # 交互式创建新 skill
# 编辑 skills/new-skill/skill.md
make validate              # 本地校验
make test                  # 测试
git add . && git commit && git push
```
→ 完全在 Skills 仓库完成

**场景 2：写文章/教程**
```
在 Obsidian 中：
1. 打开 Obsidian Vault（知识库/Claude Code）
2. 使用模板创建新文章
3. 编辑、添加标签
4. 自动同步到 OneDrive
```
→ 完全在知识库完成

**场景 3：记录 Skill 使用经验**
```
在 Obsidian 知识库中：
1. 创建笔记：02-笔记/碎片想法/xxx-skill使用心得.md
2. 可以提到 skill 名称，但不链接到源代码
3. 作为个人经验记录保存
```
→ 知识库记录，Skills 仓库不变

**场景 4：更新已有 Skill**
```bash
cd ~/Developer/skillsets
# 直接编辑 skills/xxx/skill.md
make validate && make test
git commit -m "feat: 优化 xxx skill"
git push
```
→ Skills 仓库更新

### 4.2 独立性保证

```
Skills 仓库更新 ──X──> 知识库不自动更新
知识库更新 ──X──> Skills 仓库不自动更新

优点：
✅ 互不干扰，各自演进
✅ 知识库可以随意重组，不影响 Skills
✅ Skills 更新不会污染知识库历史
✅ 职责清晰，易于维护
```

---

## 五、实施计划概要

### 5.1 Skills 仓库改造

1. 创建目录结构（scripts、docs、.github）
2. 编写自动化脚本
3. 配置 Makefile
4. 创建 GitHub 仓库
5. 配置 GitHub Actions
6. 测试符号链接和部署流程

### 5.2 知识库配置

1. 重组目录结构
2. 移动现有文件到新目录
3. 用 Obsidian 打开为 Vault
4. 安装和配置插件
5. 创建模板文件
6. 创建仪表盘

### 5.3 验证测试

1. 测试 Skills 创建、校验、部署流程
2. 测试知识库模板、搜索、标签功能
3. 确认两个系统独立运行
4. 验证 OneDrive 同步正常
5. 验证 GitHub Actions 正常

---

## 六、关键决策记录

### 6.1 为什么选择完全独立？

**优点：**
- 职责清晰，易于理解和维护
- 工具链各自优化，不互相妥协
- 降低复杂度，减少同步问题
- 知识库可以自由重组，不影响代码

**缺点（已接受）：**
- 需要在两个系统间切换
- 无法直接从知识库链接到 skill 源代码

**结论：** 优点远大于缺点，选择完全独立

### 6.2 为什么 Skills 不用 Obsidian 编辑？

- Skills 是代码，适合用代码编辑器（Cursor、VS Code）
- 需要 Git 版本控制和 CI/CD
- 需要运行测试和校验脚本
- Obsidian 对代码项目支持较弱

### 6.3 为什么知识库不用 GitHub？

- OneDrive 提供跨设备自动同步
- 知识库以消费（阅读、搜索）为主，不需要复杂的版本控制
- Obsidian 原生支持本地文件夹，OneDrive 同步更简单
- 可选：后续可以添加 Git 备份，但不作为主存储

---

## 七、成功标准

### 7.1 Skills 仓库

- ✅ GitHub 仓库创建并推送成功
- ✅ `make link` 能正确创建符号链接
- ✅ `make validate` 能校验所有 skills
- ✅ `make new` 能创建新 skill
- ✅ GitHub Actions CI 通过
- ✅ 现有 5 个 skills 正常工作

### 7.2 知识库

- ✅ Obsidian 能正常打开 Vault
- ✅ 所有现有文章正确归档
- ✅ Templater 模板能正常使用
- ✅ Dataview 仪表盘正确显示统计
- ✅ OneDrive 同步正常
- ✅ 搜索、标签、图谱功能正常

### 7.3 整体验证

- ✅ 能在 Skills 仓库创建新 skill 并推送到 GitHub
- ✅ 能在知识库创建新文章并同步到 OneDrive
- ✅ 两个系统互不干扰
- ✅ 日常工作流顺畅

---

## 八、风险和缓解

### 8.1 风险

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 现有文件移动出错 | 中 | 先备份，逐步迁移，充分测试 |
| 符号链接失效 | 高 | 保持现有目录结构，测试验证 |
| GitHub Actions 配置错误 | 低 | 先本地测试，再配置 CI |
| Obsidian 插件冲突 | 低 | 逐个安装，测试兼容性 |

### 8.2 回滚计划

如果实施失败：
1. Skills 仓库：已有 Git 历史，可以 revert
2. 知识库：OneDrive 有版本历史，可以恢复
3. 符号链接：保持现有结构不变，风险低

---

## 九、后续优化（可选）

1. Skills 仓库增加自动化测试
2. 知识库配置私有 GitHub 仓库做额外备份
3. 探索 Obsidian 发布到博客的自动化
4. Skills 文档自动生成（从 skill.md 提取）

---

**文档版本**：v1.0
**批准人**：用户
**下一步**：调用 writing-plans skill 创建详细实施计划
