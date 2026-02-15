# Obsidian Markdown Formatter

批量对 Obsidian 知识库文档进行标准 Markdown 格式化工具。

## 功能特性

- ✅ 自动识别单文件/批量模式
- ✅ 智能补全 frontmatter 元数据
- ✅ 去除标题编号前缀
- ✅ 语义化 emoji 标题标签
- ✅ 统一列表、表格、代码块格式
- ✅ 中英文间距自动调整
- ✅ 错误容错机制（跳过并继续）

## 核心原则

**只调格式，不动内容** - 原文的文字、语句、段落意思不做任何增删改。

## 使用方法

### 单文件格式化

直接提供文件路径：

```
/Users/username/Documents/notes/project-notes.md
```

### 批量格式化

提供目录路径：

```
格式化 /Users/username/Documents/notes/ 目录下的所有笔记
```

或：

```
/Users/username/Documents/notes/
```

## 格式化规则

完整的格式化规则见 `SKILL.md`，包括：

### Phase 1: Frontmatter 规范

自动补全以下字段：
- `title`: 文档标题
- `aliases`: 别名列表
- `tags`: 标签（合并正文中的 #tag）
- `category`: 分类
- `created`: 创建日期
- `modified`: 修改日期（每次格式化更新）
- `description`: 文档摘要
- `status`: 状态（draft/in-progress/complete/archived）
- `cssclasses`: CSS 类

### Phase 2: 正文格式化

包含 8 个子项：
1. 标题规范（去编号、层级调整）
2. 列表规范（统一符号、缩进）
3. 表格规范
4. 代码块规范（嵌套处理）
5. 引用规范
6. 链接与图片规范
7. 行内格式规范（中英文间距）
8. 空行与间距规范

### Phase 3: 可读性增强

- H2 标题添加语义化 emoji 前缀
- 多级标题层级梳理

### Phase 4: 完整性校验

逐项检查确保格式化质量。

## 输出示例

### 单文件模式

```
正在格式化: project-notes.md
✓ 完成

格式化摘要:
- 补全 frontmatter 字段: title, created, modified
- 合并 tags: 3 个
- 修正标题: 去除 5 处编号
- 添加 emoji: 4 个 H2 标题
- 统一列表符号: * → -
```

### 批量模式

```
找到 45 个 .md 文件

开始批量处理:
✓ 概述.md
✓ 安装指南.md
...
✓ 总结.md (45/45)

总结:
- 总计: 45 个文件
- 成功: 45 个
- 失败: 0 个
- 跳过: 0 个
```

## 安全性

- ⚠️ 直接覆盖原文件，不创建备份
- ✅ 建议在 git 仓库中使用，方便回滚
- ✅ 错误容错：跳过无权限/损坏的文件

## 排除规则

以下文件/目录自动跳过：
- `.git/` 目录
- `node_modules/` 目录
- `.obsidian/` 配置目录
- 隐藏文件（以 `.` 开头）
- 非 `.md` 文件

## 限制

- 单次最多处理 1000 个文件
- 超大文件（>10MB）会警告

## 相关文件

- `skill.json` - Skill 配置文件
- `SKILL.md` - 完整的 Skill 提示词和格式化规则
- `README.md` - 本文档

## 版本

v1.0.0
