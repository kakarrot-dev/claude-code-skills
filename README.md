# Skillsets - Claude Code Skills 管理仓库

个人 Claude Code Skills 的开发、测试和管理仓库。

## 📁 项目结构

```
skillsets/
├── .github/workflows/    # GitHub Actions CI 配置
├── skills/              # Skills 源代码
│   ├── pm/
│   ├── image-prompt-generator/
│   ├── video-prompt-generator/
│   ├── douyin-content-analyzer/
│   ├── obsidian-knowledge-writer/
│   └── obsidian-markdown-formatter/
├── scripts/             # 自动化脚本
│   ├── link-skills.sh   # 创建符号链接
│   ├── validate-skill.sh # 校验 skill 格式
│   └── new-skill.sh     # 创建新 skill
├── docs/                # 文档
│   └── plans/           # 设计文档
└── Makefile            # 快捷命令
```

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/kakarrot0109/Claude-Code-Skills.git ~/Developer/skillsets
cd ~/Developer/skillsets

# 创建符号链接到 ~/.claude/skills
make link
```

### 日常使用

```bash
# 创建新 skill
make new

# 校验所有 skills
make validate

# 运行测试
make test

# 查看所有命令
make help
```

## 📝 Skill 开发流程

### 1. 设计阶段

创建设计文档：
```bash
docs/plans/YYYY-MM-DD-<skill-name>-design.md
```

### 2. 实现阶段

创建新 skill：
```bash
make new
# 按提示输入 skill 名称和描述
```

编辑 skill 文件：
- `skills/<skill-name>/skill.json` - 配置
- `skills/<skill-name>/SKILL.md` - 提示词

### 3. 测试阶段

```bash
# 校验格式
make validate

# 在 Claude Code 中测试
/<skill-name>
```

### 4. 部署阶段

```bash
# 提交代码
git add skills/<skill-name>/
git commit -m "feat: add <skill-name> skill"
git push
```

## 🔧 自动化脚本

### link-skills.sh

创建符号链接到 `~/.claude/skills`：
```bash
./scripts/link-skills.sh
# 或
make link
```

### validate-skill.sh

校验单个 skill 格式：
```bash
./scripts/validate-skill.sh skills/pm
```

### new-skill.sh

交互式创建新 skill：
```bash
./scripts/new-skill.sh
# 或
make new
```

## 📊 CI/CD

GitHub Actions 自动运行：
- ✅ Skill 格式校验
- ✅ skill.json 字段检查
- ✅ SKILL.md 存在性检查

每次推送到 `main` 或创建 PR 时自动触发。

## 📚 文档

- 项目说明：`.claude/CLAUDE.md`
- 设计文档：`docs/plans/`

## 🤝 贡献

遵循以下原则：
- **设计先行** - 先写设计文档
- **测试验证** - 充分测试后再合并
- **代码规范** - 遵循命名和提交规范
- **文档完整** - 保持文档同步更新

## 📄 License

Private repository - All rights reserved

---

**当前 Skills:** 6 个
**最后更新:** 2026-02-16
