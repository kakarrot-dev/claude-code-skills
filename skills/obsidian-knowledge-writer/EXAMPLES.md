# 使用示例

## 示例 1：从 Python 代码调用

```python
from knowledge_writer import KnowledgeWriter

# 初始化写入器
writer = KnowledgeWriter()

# 准备内容
content = {
    "title": "Python 装饰器详解",
    "summary": "深入理解 Python 装饰器的原理和应用场景",
    "key_points": [
        "装饰器本质是高阶函数",
        "使用 @ 语法糖简化调用",
        "可以叠加使用多个装饰器"
    ],
    "detailed_notes": """
## 什么是装饰器

装饰器是 Python 中一种特殊的语法，用于修改函数或类的行为...

## 基本用法

```python
def my_decorator(func):
    def wrapper():
        print("Before")
        func()
        print("After")
    return wrapper
```
    """,
    "concepts": [
        {
            "name": "高阶函数",
            "definition": "接受函数作为参数或返回函数的函数"
        }
    ],
    "suggestions": [
        "优先使用标准库的装饰器（如 @property）",
        "复杂装饰器使用 functools.wraps 保留元数据"
    ],
    "metadata": {
        "difficulty": "进阶",
        "keywords": ["Python", "装饰器", "高阶函数", "元编程"],
        "scenarios": "Python 开发、代码复用、AOP 编程"
    }
}

# 写入知识库
result = writer.write_knowledge(
    content,
    source_type="article",
    source_file="decorator_tutorial.md"
)

if result['success']:
    print(f"✓ 文档已保存：{result['document_path']}")
    print(f"  分类：{result['topic']}")
else:
    print(f"✗ 失败：{result['error']}")
```

## 示例 2：从 JSON 文件写入

```bash
# 准备 content.json
cat > content.json << EOF
{
  "title": "Git Rebase 完全指南",
  "summary": "掌握 Git Rebase 的使用技巧和注意事项",
  "key_points": [
    "rebase 可以保持提交历史线性",
    "黄金法则：不要 rebase 已推送的提交",
    "交互式 rebase 可以修改历史"
  ],
  "detailed_notes": "...",
  "metadata": {
    "difficulty": "进阶",
    "keywords": ["Git", "Rebase", "版本控制"],
    "scenarios": "团队协作、代码审查"
  }
}
EOF

# 使用命令行工具
python3 scripts/knowledge_writer.py content.json --source-type article
```

## 示例 3：从其他 Skill 调用

### 场景：Web 文章分析 Skill

```python
# web_article_analyzer.py

import sys
import os
sys.path.append('/path/to/obsidian-knowledge-writer/scripts')

from knowledge_writer import KnowledgeWriter

class WebArticleAnalyzer:
    def __init__(self):
        self.writer = KnowledgeWriter()

    def analyze_and_save(self, url: str, article_text: str):
        """分析网页文章并保存到知识库"""

        # 1. 使用 Claude 分析文章
        analysis = self.analyze_with_claude(article_text)

        # 2. 构造标准内容格式
        content = {
            "title": analysis['title'],
            "summary": analysis['summary'],
            "key_points": analysis['key_points'],
            "detailed_notes": analysis['detailed_notes'],
            "metadata": {
                "difficulty": "入门",
                "keywords": analysis['keywords'],
                "scenarios": "网页收藏"
            },
            "original_content": article_text,
            "source_url": url
        }

        # 3. 调用 Obsidian Knowledge Writer
        result = self.writer.write_knowledge(
            content,
            source_type="web",
            source_file=url
        )

        return result
```

### 场景：对话记录保存 Skill

```python
# conversation_saver.py

from knowledge_writer import KnowledgeWriter

class ConversationSaver:
    def __init__(self):
        self.writer = KnowledgeWriter()

    def save_conversation(self, conversation: list):
        """保存重要对话到知识库"""

        # 提取对话主题和要点
        content = {
            "title": f"对话记录 - {conversation['topic']}",
            "summary": "本次对话讨论了...",
            "key_points": self.extract_key_points(conversation),
            "detailed_notes": self.format_conversation(conversation),
            "metadata": {
                "difficulty": "通用",
                "keywords": conversation['tags'],
                "scenarios": "对话回顾"
            }
        }

        result = self.writer.write_knowledge(
            content,
            source_type="conversation"
        )

        return result
```

## 示例 4：批量导入

```python
import json
import glob
from knowledge_writer import KnowledgeWriter

writer = KnowledgeWriter()

# 批量导入所有 JSON 文件
for json_file in glob.glob("content/*.json"):
    with open(json_file, 'r', encoding='utf-8') as f:
        content = json.load(f)

    result = writer.write_knowledge(content, source_type="article")

    if result['success']:
        print(f"✓ {json_file} -> {result['topic']}")
    else:
        print(f"✗ {json_file}: {result['error']}")
```

## 内容格式规范

### 必需字段

```json
{
  "title": "文档标题",
  "summary": "简短摘要（2-3句话）",
  "key_points": ["要点1", "要点2", "..."],
  "detailed_notes": "详细内容（支持 Markdown）"
}
```

### 可选字段

```json
{
  "steps": [
    {
      "number": 1,
      "title": "步骤标题",
      "operation": "具体操作",
      "parameters": "参数说明",
      "notes": "注意事项"
    }
  ],
  "concepts": [
    {
      "name": "概念名称",
      "definition": "定义说明"
    }
  ],
  "suggestions": ["建议1", "建议2"],
  "metadata": {
    "difficulty": "入门/进阶/高级",
    "keywords": ["关键词1", "关键词2"],
    "scenarios": "适用场景"
  },
  "original_content": "原始内容（可选）",
  "language": "zh/en",
  "duration": 0
}
```

## 支持的来源类型

- `article` - 文章
- `video` - 视频
- `conversation` - 对话记录
- `web` - 网页
- `podcast` - 播客
- `book` - 书籍摘要
- `course` - 课程笔记
- `meeting` - 会议记录
- 自定义类型

## 高级功能

### 禁用自动分类

```python
result = writer.write_knowledge(
    content,
    auto_classify=False  # 使用 content['metadata']['topic']
)
```

### 自定义配置

```python
writer = KnowledgeWriter(config_path="/path/to/custom/config.yaml")
```
