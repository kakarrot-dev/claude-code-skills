# 项目配置说明

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 配置文件位置

`~/.claude/skills/daily-report/memory/projects/{项目名}/config.md`

---

## 配置文件格式

```markdown
# {项目名} - 日报配置

- 项目名称: {项目名}
- 仓库路径: {仓库绝对路径}
- 文档输出路径: {文档输出绝对路径}
```

**示例**：
```markdown
# boss-agi - 日报配置

- 项目名称: boss-agi
- 仓库路径: /Users/username/projects/boss-agi
- 文档输出路径: /Users/username/projects/boss-agi/docs/daily-reports
```

---

## 首次配置流程

### 1. 识别项目
1. 尝试获取 git remote：`git remote get-url origin`
2. 提取仓库名作为项目标识
3. 若无 git remote，使用当前目录名

### 2. 收集信息
通过对话收集三项信息：
- **项目名称**：用于记忆目录命名和报告标题
- **仓库路径**：git 仓库的绝对路径（默认当前工作目录）
- **文档输出路径**：日报文件保存位置（默认 `{仓库路径}/docs/daily-reports`）

### 3. 创建配置文件
在 `memory/projects/{项目名}/config.md` 创建配置。

---

## 配置读取

后续运行时，根据当前工作目录识别项目，读取对应配置文件。
