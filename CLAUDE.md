# Skillsets 项目规范

这是一个 Claude Code Skills 管理仓库，包含 15 个主 skill 和 26 个子 skill。

## 项目定位

- **类型**：Claude Code Skills 开发和管理仓库
- **用途**：个人 AI 工作流工具集，覆盖内容创作、产品开发、知识管理
- **部署**：通过符号链接到 `~/.claude/skills` 使用

## 📦 2026-03-27 重构成果

### 标准工程化改造完成

- ✅ 重构 3 个大型 skills（daily-report, douyin-content-analyzer, xiaohongshu-replicator）
- ✅ 平均减少 54% 行数，提高可维护性
- ✅ 提取 3 个独立 skills（audio-transcriber, git-commit-analyzer, image-generator）
- ✅ 建立共享工具库（`skills/_shared/`）
- ✅ 制定工程规范（`docs/standards/`）

### 新增共享工具库

**位置**: `skills/_shared/`

**scripts/**:
- `poe_api.py` - Poe API 图片生成封装
- `whisper_api.py` - Whisper 音频转录封装
- `file_utils.py` - 文件格式检测和处理

**references/**:
- `api-standards.md` - API 调用规范
- `error-handling.md` - 错误处理模式
- `output-formats.md` - 输出格式规范

### 工程规范文档

**位置**: `docs/standards/`

- `skill-structure-guide.md` - Skill 结构规范（渐进式加载、文件大小限制）
- `naming-conventions.md` - 命名规范（kebab-case、snake_case）
- `testing-guide.md` - 测试指南（格式校验、功能测试）

详见：[重构完成报告](docs/plans/2026-03-27-refactoring-completion-report.md)

## 核心原则

### 代码质量
- Skills 必须通过 `make validate` 校验
- SKILL.md 必须包含完整的 YAML frontmatter
- 子 skill 必须标记 `user-invocable: false`
- 提交前必须在 Claude Code 中实测通过

### 文件组织
- 每个 skill 独立目录：`skills/<skill-name>/`
- 主入口：`SKILL.md`（YAML + 提示词）
- 子 skill：`<sub-name>/SKILL.md`
- 辅助文件：`memory/`、`references/`、脚本等
- 设计文档：`docs/plans/YYYY-MM-DD-<skill-name>-design.md`

### 命名规范
- Skill 名称：小写字母 + 连字符（`my-skill`）
- 子 skill：父级前缀 + 冒号（`parent:sub`）
- 文件名：kebab-case
- 目录名：kebab-case

## Skill 开发流程

### 1. 设计阶段
在 `docs/plans/` 创建设计文档，明确：
- 功能范围和边界
- 输入输出格式
- 依赖的外部工具/API
- 子 skill 拆分策略

### 2. 实现阶段
```bash
# 使用脚本创建新 skill
make new

# 或手动创建
mkdir -p skills/<skill-name>
touch skills/<skill-name>/SKILL.md
```

SKILL.md 基本结构：
```yaml
---
name: skill-name
description: 简短描述。触发条件：关键词1、关键词2。
---

# Skill 提示词内容
```

### 3. 测试阶段
```bash
# 格式校验
make validate

# 创建符号链接
make link

# 在 Claude Code 中测试
/<skill-name>
```

### 4. 提交规范
```bash
git add skills/<skill-name>/
git commit -m "feat(<skill-name>): 简短描述"
git push
```

Commit 类型：
- `feat`: 新增 skill 或重大功能
- `fix`: Bug 修复
- `refactor`: 重构（不改变功能）
- `docs`: 文档更新
- `chore`: 构建/工具链变更

## 常用工具和依赖

### Python 环境
- 使用系统 Python 3.x
- 依赖通过 `pip install` 安装
- 常用库：`openai`、`anthropic`、`requests`、`Pillow`

### 外部 API
- **Poe API**：图片生成（nano-banana-pro、Seedream 等）
- **Gemini API**：图片生成、内容分析
- **OpenAI Whisper**：音频转录
- **Anthropic Claude**：文本生成和分析

### 文件路径约定
- **知识库根目录**：`~/Library/CloudStorage/OneDrive-个人/知识库/`
- **小红书发布库**：`知识库/小红书发布库/YYYY-MM-DD-{风格}{人群}桌搭/`
- **参考图库**：`知识库/小红书参考图/`
- **AI 论文库**：`知识库/AI-Paper-Hub/`

### Makefile 命令
```bash
make link      # 创建符号链接到 ~/.claude/skills
make validate  # 校验所有 skills 格式
make new       # 创建新 skill（交互式）
make test      # 运行测试（如果有）
make help      # 显示所有命令
```

## 开发注意事项

### Skill 设计原则
- **单一职责**：每个 skill 只做一件事，做好一件事
- **可组合性**：通过子 skill 实现复杂流程，主入口负责路由
- **幂等性**：相同输入应产生相同输出，避免副作用
- **错误处理**：明确失败场景，提供清晰的错误提示

### 子 skill 拆分策略
适合拆分为子 skill 的场景：
- 流程有明确的阶段划分（分析→生成→审核）
- 某个步骤可以独立复用
- 单个 SKILL.md 超过 500 行

不需要拆分的场景：
- 简单的单步操作
- 步骤之间强耦合，无法独立运行

### 性能优化
- 大文件读取使用流式处理
- 批量操作显示进度（TaskCreate/TaskUpdate）
- API 调用添加重试机制和超时控制
- 图片处理前检查文件大小，必要时压缩

### 安全规范
- **禁止硬编码 API Key**：使用环境变量或配置文件
- **敏感信息过滤**：日志和输出中不包含密钥、密码
- **路径验证**：文件操作前验证路径合法性
- **用户确认**：删除文件等破坏性操作前必须确认

## 项目特定规则

### 图片生成 Skills
- **模型选择**：nano-banana-pro 为主力模型（摄影质感最佳）
- **格式处理**：Poe API 返回 PNG，需自动检测文件头修正扩展名
- **一致性限制**：文本提示词无法保证跨图一致性，需 ControlNet/IP-Adapter
- **输出路径**：统一使用 OneDrive 知识库路径

### 知识库 Skills
- **Obsidian 格式**：YAML frontmatter + Markdown body
- **分类体系**：通过 `tags` 和目录结构双重组织
- **索引更新**：新增文档后更新对应的索引文件
- **双语支持**：AI 论文等内容保留原文 + 中文翻译

### 产品开发 Skills
- **多项目支持**：通过 `memory/projects/` 区分不同项目
- **游标机制**：使用时间戳游标实现增量更新
- **Git 集成**：从提交记录生成报告，不修改 Git 历史

### 文档生成 Skills
- **截图策略**：分层截图（全局→模块→细节）
- **Figma 集成**：优先使用 Figma MCP 工具
- **本地服务器**：支持 localhost 开发服务器截图

## 故障排查

### Skill 无法触发
1. 检查符号链接：`ls -la ~/.claude/skills/`
2. 重新创建链接：`make link`
3. 检查 frontmatter 格式：`make validate`
4. 重启 Claude Code

### API 调用失败
1. 检查环境变量是否设置
2. 验证 API Key 有效性
3. 检查网络连接和代理设置
4. 查看 API 配额和限流

### 文件路径错误
1. 确认 OneDrive 已同步
2. 检查路径中的特殊字符
3. 使用绝对路径而非相对路径
4. 验证目录权限

### Python 依赖问题
```bash
# 重新安装依赖
pip install --upgrade openai anthropic requests Pillow

# 检查 Python 版本
python3 --version
```

## 维护指南

### 定期维护
- **每月**：检查依赖更新，运行 `make validate`
- **每季度**：审查 skill 使用频率，清理无用 skill
- **版本发布**：更新 README.md 中的 skill 数量和更新日期

### 文档同步
- 新增 skill 后更新 README.md 的 Skills 一览表
- 重大变更记录在 `docs/plans/` 中
- 子 skill 变更同步更新主 skill 的文档

### 性能监控
- 关注 API 调用次数和成本
- 记录大文件处理的耗时
- 优化频繁使用的 skill

## 协作规范

### 与 Claude 协作
- **明确意图**：清晰描述需求，提供必要的上下文
- **分步执行**：复杂任务拆解为多个步骤
- **验证结果**：每步完成后检查输出是否符合预期
- **迭代优化**：根据实际使用反馈持续改进

### Skill 间协作
- **链式调用**：一个 skill 的输出作为另一个的输入
- **共享资源**：通过 `memory/` 目录共享状态
- **避免循环依赖**：skill 之间保持单向依赖关系

### 版本控制
- **分支策略**：`main` 为稳定版本，功能开发使用 feature 分支
- **提交粒度**：每个 commit 只包含一个逻辑变更
- **PR 审查**：重大变更通过 PR 流程，触发 CI 检查

## 快速参考

### 创建新 Skill
```bash
make new
# 或
mkdir -p skills/my-skill
cat > skills/my-skill/SKILL.md << 'EOF'
---
name: my-skill
description: 描述。触发条件。
---

# Skill 内容
EOF
make link
```

### 调试 Skill
```bash
# 格式检查
make validate

# 查看符号链接
ls -la ~/.claude/skills/my-skill

# 在 Claude Code 中测试
/my-skill
```

### 常见路径
- Skills 源码：`~/Developer/skillsets/skills/`
- 符号链接：`~/.claude/skills/`
- 知识库：`~/Library/CloudStorage/OneDrive-个人/知识库/`
- 设计文档：`~/Developer/skillsets/docs/plans/`

---

**项目状态**：11 个主 skill + 26 个子 skill
**最后更新**：2026-03-26
