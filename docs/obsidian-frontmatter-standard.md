# Obsidian Frontmatter 标准规范

本文档定义了 Obsidian 知识库文档的统一 frontmatter（YAML 元数据）标准。

## 设计原则

1. **一致性** - 所有 Obsidian 相关 skill 必须遵循相同的规范
2. **可扩展性** - 支持通用字段 + 特定类型的扩展字段
3. **兼容性** - 与 Obsidian 官方规范保持兼容

## 适用 Skills

- `obsidian-knowledge-writer` - 生成新文档时使用
- `obsidian-markdown-formatter` - 格式化文档时遵循

---

## 通用基础字段（必需）

所有 Obsidian 文档都必须包含以下字段：

```yaml
---
title: "文档标题"
aliases: []
tags:
  - 标签1
  - 标签2
category: "分类"
created: 2024-01-15
modified: 2024-01-15
description: "一句话摘要"
status: complete
type: note
cssclasses: []
---
```

### 字段说明

| 字段 | 类型 | 必需 | 说明 | 示例 |
|:---|:---|:---:|:---|:---|
| `title` | string | ✅ | 文档标题，**必须用双引号包裹** | `"Python 教程"` |
| `aliases` | array | ✅ | 文档别名列表，无别名时为空数组 `[]` | `["Python", "py"]` |
| `tags` | array | ✅ | 标签列表，全小写，多词用连字符 | `["python", "编程"]` |
| `category` | string | ✅ | 主分类，用双引号包裹，无分类时为空字符串 `""` | `"编程"` |
| `created` | date | ✅ | 创建日期，格式 `YYYY-MM-DD`，**不加引号** | `2024-01-15` |
| `modified` | date | ✅ | 修改日期，格式 `YYYY-MM-DD`，**不加引号** | `2024-01-20` |
| `description` | string | ✅ | 一句话摘要（50-100字），用双引号包裹 | `"介绍 Python 基础语法"` |
| `status` | enum | ✅ | 文档状态，无引号 | `draft` / `in-progress` / `complete` / `archived` |
| `type` | enum | ✅ | 文档类型，无引号 | `note` / `video-note` / `article` / `reference` |
| `cssclasses` | array | ✅ | CSS 类列表，无类时为空数组 `[]` | `["wide"]` |

### 字段顺序

字段必须按以上表格顺序排列，保持一致性。

### 格式要求

1. **引号规则**
   - 字符串值：使用双引号 `""`
   - 日期值：不加引号
   - 枚举值：不加引号
   - 数组：使用 YAML 列表格式

2. **数组格式**
   ```yaml
   # 空数组
   aliases: []

   # 单项数组
   tags:
     - python

   # 多项数组
   tags:
     - python
     - 编程
     - 教程
   ```

3. **空值处理**
   - 空字符串：`""`
   - 空数组：`[]`
   - 不允许省略字段

---

## 文档类型扩展字段

根据 `type` 字段值，可以添加特定的扩展字段。

### type: note（普通笔记）

无额外字段，仅使用通用基础字段。

```yaml
---
title: "我的学习笔记"
aliases: []
tags:
  - 笔记
category: "个人"
created: 2024-01-15
modified: 2024-01-15
description: "日常学习记录"
status: in-progress
type: note
cssclasses: []
---
```

### type: video-note（视频笔记）

视频笔记专用扩展字段：

```yaml
---
# ... 通用基础字段 ...
type: video-note

# 视频专用扩展字段
video_type: 教程类
duration: 5分30秒
language: zh
difficulty: 入门
source: video-ac5d61.mp4
---
```

| 字段 | 类型 | 必需 | 说明 | 示例 |
|:---|:---|:---:|:---|:---|
| `video_type` | enum | ✅ | 视频类型 | `教程类` / `知识分享` / `产品演示` |
| `duration` | string | ✅ | 视频时长 | `5分30秒` / `1时20分` |
| `language` | enum | ✅ | 主要语言 | `zh` / `en` / `ja` |
| `difficulty` | enum | ⚪ | 难度等级（可选） | `入门` / `进阶` / `高级` |
| `source` | string | ✅ | 来源文件名或 URL | `video.mp4` / `https://...` |

**完整示例：**

```yaml
---
title: "AI绘画 · Flux 提示词创作技巧"
aliases:
  - Flux教程
  - AI绘画教程
tags:
  - AI绘画
  - 提示词
  - Flux
  - 教程
category: "AI绘画"
created: 2024-02-13
modified: 2024-02-13
description: "介绍 Flux 模型的提示词创作核心技巧，包括五模块结构、具体化原则、专业词汇使用等"
status: complete
type: video-note
cssclasses: []

# 视频专用字段
video_type: 教程类
duration: 5分30秒
language: zh
difficulty: 入门
source: flux_tutorial.mp4
---
```

### type: article（文章）

文章类文档的扩展字段：

```yaml
---
# ... 通用基础字段 ...
type: article

# 文章专用扩展字段（可选）
author: "作者名"
url: "https://..."
published: 2024-01-15
---
```

| 字段 | 类型 | 必需 | 说明 | 示例 |
|:---|:---|:---:|:---|:---|
| `author` | string | ⚪ | 原作者 | `"张三"` |
| `url` | string | ⚪ | 原文链接 | `"https://example.com"` |
| `published` | date | ⚪ | 原文发布日期 | `2024-01-15` |

### type: reference（参考资料）

参考资料的扩展字段：

```yaml
---
# ... 通用基础字段 ...
type: reference

# 参考资料专用字段（可选）
isbn: "978-3-16-148410-0"
publisher: "出版社"
edition: "第2版"
---
```

---

## 字段处理规则

### 自动填充规则

当字段缺失时，skill 应按以下规则自动填充：

| 字段 | 自动填充规则 |
|:---|:---|
| `title` | 取文档内第一个 `# 标题`，若无则取文件名 |
| `aliases` | 空数组 `[]` |
| `tags` | 合并 frontmatter 与正文行内 `#tag`，去重，全小写 |
| `category` | 根据文件夹路径推断，或留空字符串 `""` |
| `created` | 文件创建日期或当前日期 |
| `modified` | 当前日期 |
| `description` | 取正文第一段前 100 字 |
| `status` | 默认 `complete` |
| `type` | 默认 `note` |
| `cssclasses` | 空数组 `[]` |

### 标签规范化

标签必须遵循以下规则：

1. **全小写** - `Python` → `python`
2. **多词连字符** - `AI 绘画` → `ai-绘画`
3. **合并去重** - frontmatter 标签 + 正文 `#tag` 合并后去重
4. **YAML 列表格式** - 每个标签独占一行

```yaml
# ✅ 正确
tags:
  - python
  - ai-绘画
  - 教程

# ❌ 错误
tags: [Python, AI绘画, 教程]  # 不使用行内数组
tags: python, ai-绘画         # 不使用逗号分隔
```

### 分类规范

category 字段应该：
1. 使用有意义的分类名称
2. 避免过度细分（建议 10-20 个主分类）
3. 可以使用文件夹名称作为分类

```yaml
# ✅ 好的分类
category: "AI绘画"
category: "编程"
category: "产品设计"

# ❌ 避免过度细分
category: "AI绘画/Flux/提示词"  # 太细
```

---

## 完整示例对比

### 示例 1：普通笔记

```yaml
---
title: "Git 使用笔记"
aliases:
  - Git笔记
tags:
  - git
  - 版本控制
  - 工具
category: "开发工具"
created: 2024-01-15
modified: 2024-02-10
description: "记录 Git 的常用命令和最佳实践"
status: in-progress
type: note
cssclasses: []
---
```

### 示例 2：视频笔记

```yaml
---
title: "AI绘画 · Stable Diffusion 入门教程"
aliases:
  - SD教程
  - Stable Diffusion教程
tags:
  - ai-绘画
  - stable-diffusion
  - 教程
  - 入门
category: "AI绘画"
created: 2024-02-13
modified: 2024-02-13
description: "介绍 Stable Diffusion 的基本概念、安装方法和使用技巧"
status: complete
type: video-note
cssclasses: []

# 视频专用字段
video_type: 教程类
duration: 15分20秒
language: zh
difficulty: 入门
source: sd_tutorial_001.mp4
---
```

### 示例 3：网络文章

```yaml
---
title: "如何成为一名优秀的产品经理"
aliases: []
tags:
  - 产品经理
  - 职业发展
  - 管理
category: "产品管理"
created: 2024-01-20
modified: 2024-01-20
description: "分享产品经理的核心能力和成长路径"
status: complete
type: article
cssclasses: []

# 文章专用字段
author: "张三"
url: "https://example.com/pm-guide"
published: 2023-12-15
---
```

---

## 验证清单

使用以下清单验证 frontmatter 是否符合标准：

```markdown
- [ ] 所有必需字段都存在
- [ ] 字段顺序符合规范
- [ ] `title` 使用双引号包裹
- [ ] `tags` 全小写，多词用连字符
- [ ] `created` 和 `modified` 格式为 YYYY-MM-DD，无引号
- [ ] `status` 值为 draft/in-progress/complete/archived 之一
- [ ] `type` 值为 note/video-note/article/reference 之一
- [ ] 如果 type=video-note，包含所有视频专用字段
- [ ] 数组格式正确（每项独占一行）
- [ ] 无多余的空字段或未定义字段
- [ ] YAML 语法正确，可被解析器正确解析
```

---

## 迁移指南

### 从旧格式迁移到新格式

**旧格式（obsidian-knowledge-writer v1）：**
```yaml
---
title: AI绘画 · 提示词创作三法
type: 视频笔记
created: 2024-02-13
video_type: 教程类
duration: 5分30秒
language: zh
topic: AI绘画
difficulty: 入门
tags:
  - AI绘画
  - 提示词
source: video.mp4
---
```

**新格式（统一规范）：**
```yaml
---
title: "AI绘画 · 提示词创作三法"         # 添加引号
aliases: []                              # 新增
tags:
  - ai-绘画                              # 小写化
  - 提示词
category: "AI绘画"                       # topic → category，添加引号
created: 2024-02-13
modified: 2024-02-13                     # 新增
description: "介绍 AI 绘画提示词创作的三个核心方法"  # 新增
status: complete                         # 新增
type: video-note                         # 视频笔记 → video-note
cssclasses: []                           # 新增

# 视频专用字段
video_type: 教程类
duration: 5分30秒
language: zh
difficulty: 入门
source: video.mp4
---
```

**字段映射表：**

| 旧字段 | 新字段 | 转换规则 |
|:---|:---|:---|
| `topic` | `category` | 直接重命名，添加引号 |
| `type: 视频笔记` | `type: video-note` | 改为英文枚举值 |
| - | `aliases` | 新增，默认 `[]` |
| - | `modified` | 新增，使用当前日期 |
| - | `description` | 新增，从正文提取 |
| - | `status` | 新增，默认 `complete` |
| - | `cssclasses` | 新增，默认 `[]` |

---

## 版本历史

| 版本 | 日期 | 变更说明 |
|:---|:---|:---|
| 1.0 | 2024-02-16 | 初始版本，统一 obsidian-knowledge-writer 和 obsidian-markdown-formatter 规范 |

---

---

## Markdown 内容格式化最佳实践

除了 frontmatter 规范外，文档正文也应遵循统一的 Markdown 格式化标准。

### 代码块使用规范

#### 编程代码

所有编程代码必须使用围栏式代码块，并标注语言：

```python
def hello():
    print("Hello, World!")
```

#### 非代码内容也需要代码块

以下非代码内容也必须用代码块包裹：

**1. 目录树结构** - 使用 `tree` 或空白

```tree
project/
├── src/
│   ├── main.py
│   └── utils.py
└── README.md
```

**2. 流程图**

Mermaid 流程图 - 使用 `mermaid`：

```mermaid
graph TD
    A[开始] --> B[处理]
    B --> C[结束]
```

Graphviz/DOT 流程图 - 使用 `dot`：

```dot
digraph G {
    A -> B -> C
}
```

**3. ASCII 艺术/框线** - 使用 `txt` 或空白

```txt
┌─────────────┐
│   Header    │
├─────────────┤
│   Content   │
└─────────────┘
```

**4. 命令行输出** - 使用 `console` 或 `shell`

```console
$ git status
On branch main
Your branch is up to date.
```

**5. 配置文件示例** - 使用对应的语言标识

```yaml
name: example
config:
  enabled: true
```

```json
{
  "name": "example",
  "version": "1.0"
}
```

#### 嵌套代码块规则

当文档中包含 Markdown 代码示例时，外层反引号数量必须多于内层：

- 内层 3 个反引号 → 外层至少 4 个
- 内层 4 个反引号 → 外层至少 5 个
- 以此类推

示例：

`````markdown
````markdown
这是示例：

```python
print("hello")
```
````
`````

### 常用语言标识快速参考

| 内容类型 | 语言标识 |
|:---|:---|
| Python | `python` |
| JavaScript | `javascript` |
| Bash/Shell | `bash` |
| YAML | `yaml` |
| JSON | `json` |
| Markdown | `markdown` |
| 目录树 | `tree` |
| Mermaid 流程图 | `mermaid` |
| DOT 流程图 | `dot` |
| 命令行 | `console` |
| 纯文本 | `text` |

详细的格式化规则请参考 `skills/obsidian-markdown-formatter/SKILL.md`。

---

## 参考资源

- [Obsidian 官方文档 - Properties](https://help.obsidian.md/Editing+and+formatting/Properties)
- [YAML 规范](https://yaml.org/spec/1.2.2/)
- `skills/obsidian-knowledge-writer/SKILL.md`
- `skills/obsidian-markdown-formatter/SKILL.md`
