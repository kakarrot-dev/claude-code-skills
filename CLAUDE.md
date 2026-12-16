# Claude Code Skills

Claude Code Skills 开发和管理仓库。通过符号链接到 `~/.claude/skills` 使用。

## 核心规则

- SKILL.md 必须包含完整的 YAML frontmatter（name + description）
- 子 skill 必须标记 `user-invocable: false`
- 提交前运行 `make validate` 确保格式正确
- 新增/修改 skill 后运行 `make link` 更新符号链接
- Commit 格式：`feat|fix|refactor|docs|chore(<skill-name>): 描述`
- 新增、删除或重命名 skill 后，同步更新 README.md 的 Skills 一览表，并验证 `/<skill-name>` 能正常触发

## 文件组织

```
skills/<skill-name>/
├── SKILL.md              # 主入口（YAML + 提示词）
├── <sub-name>/SKILL.md   # 子 skill
├── memory/               # 状态/缓存
├── references/           # 参考文档
└── *.py / *.sh           # 脚本
```

- 命名一律 kebab-case（目录、文件、skill 名称）
- 子 skill 用冒号分隔：`parent:sub`
- 共享工具库：`skills/_shared/`（scripts/ + references/）
- 设计文档：`docs/plans/YYYY-MM-DD-<topic>-design.md`
- 工程规范：`docs/standards/`

## 常用命令

```
make link      # 符号链接到 ~/.claude/skills
make validate  # 校验格式
make new       # 创建新 skill
make help      # 所有命令
```

## 子 skill 拆分判断

拆分：流程有明确阶段、步骤可独立复用、单文件超 500 行
不拆：单步操作、步骤强耦合
