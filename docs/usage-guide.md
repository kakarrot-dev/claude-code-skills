# Skills 仓库 + 知识库使用指南

## 日常工作流

### Skills 开发

**创建新 Skill：**
```bash
cd ~/Developer/skillsets
make new
# 按提示输入名称和描述
```

**编辑 Skill：**
```bash
# 使用你喜欢的编辑器
cursor skills/new-skill/SKILL.md
# 或
code skills/new-skill/SKILL.md
```

**验证和测试：**
```bash
# 校验格式
make validate

# 更新符号链接（如果需要）
make link

# 在 Claude Code 中测试
/new-skill
```

**提交到 GitHub：**
```bash
git add skills/new-skill/
git commit -m "feat: add new-skill"
git push
```

---

### 知识库使用

**打开知识库：**
```bash
open -a Obsidian
# Vault 位置: ~/Library/CloudStorage/OneDrive-个人/知识库
```

**创建文章：**
1. ⌘+N 创建新笔记
2. 移动到 `01-文章/`
3. ⌘+P → "Templater: Insert Template" → 选择文章模板
4. 编辑内容
5. 自动同步到 OneDrive

**创建笔记：**
1. ⌘+N 创建新笔记（自动在 `02-笔记/碎片想法/`）
2. 使用笔记模板
3. 编辑内容

**查找内容：**
- ⌘+O：快速打开文件
- ⌘+Shift+F：全局搜索
- ⌘+G：图谱视图

---

## 两个系统的边界

### ✅ Skills 仓库（GitHub）

用途：
- Skill 源代码
- 自动化脚本
- CI/CD 配置
- 技术文档

工具：
- Git + GitHub
- Cursor / VS Code
- Terminal + Make

### ✅ 知识库（OneDrive + Obsidian）

用途：
- 文章和教程
- 笔记和灵感
- 学习记录
- 内容创作

工具：
- Obsidian
- Templater
- Dataview
- OneDrive

### ❌ 不要混淆

- 不要在知识库放 skill 源代码
- 不要在 skills 仓库写文章
- 保持两个系统独立

---

## 常见任务

### 1. 开发新 Skill

```bash
# 在 skills 仓库
cd ~/Developer/skillsets
make new
# ... 编辑和测试 ...
git add skills/xxx/
git commit -m "feat: add xxx skill"
git push
```

### 2. 写文章

```
# 在 Obsidian 中
⌘+N → 01-文章/ → 使用模板 → 编辑 → 自动同步
```

### 3. 记录想法

```
# 在 Obsidian 中
⌘+N → 02-笔记/碎片想法/ → 使用模板 → 快速记录
```

### 4. 更新 Skill

```bash
# 在 skills 仓库
cd ~/Developer/skillsets
# 编辑 skills/xxx/SKILL.md
make validate
git commit -am "feat: update xxx skill"
git push
```

### 5. 查看知识库统计

```
# 在 Obsidian 中
打开 00-首页/仪表盘.md
```

---

## 故障排除

### Skills 仓库

**问题：符号链接失效**
```bash
cd ~/Developer/skillsets
make link
```

**问题：CI 失败**
```bash
make validate  # 本地验证
gh run list    # 查看 CI 日志
```

**问题：无法推送到 GitHub**
```bash
git remote -v  # 检查远程配置
gh auth status # 检查认证状态
```

### 知识库

**问题：Dataview 不工作**
1. Settings → Community plugins
2. 确认 Dataview 已启用
3. 重启 Obsidian

**问题：模板不工作**
1. Settings → Templater
2. 检查模板文件夹设置为 `04-模板`
3. 重新加载 Obsidian

**问题：OneDrive 未同步**
1. 检查网络连接
2. 检查 OneDrive 应用状态
3. 手动触发同步

---

## 快捷键速查

### Skills 仓库

```bash
make help      # 查看所有命令
make link      # 创建符号链接
make validate  # 校验 skills
make new       # 创建新 skill
```

### Obsidian

```
⌘+N           # 新建笔记
⌘+O           # 快速打开
⌘+P           # 命令面板
⌘+Shift+F     # 全局搜索
⌘+G           # 图谱视图
⌘+E           # 切换编辑/阅读模式
⌘+,           # 设置
[[            # 创建内部链接
```

---

**最后更新：** 2026-02-15
