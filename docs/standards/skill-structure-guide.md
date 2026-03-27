# Skill 结构规范指南

**版本**: v1.0
**更新日期**: 2026-03-27

---

## 一、目录结构

### 标准结构
```
skill-name/
├── SKILL.md              # 必需：主入口文件
├── references/           # 可选：详细文档
│   ├── guide.md
│   └── examples.md
├── scripts/              # 可选：可执行脚本
│   ├── process.py
│   └── utils.py
└── memory/               # 可选：状态存储
    └── state.json
```

### 子 Skill 结构
```
parent-skill/
├── SKILL.md              # 主入口（路由逻辑）
├── sub-skill-1/
│   └── SKILL.md          # 子 skill
└── sub-skill-2/
    └── SKILL.md
```

---

## 二、SKILL.md 规范

### 2.1 Frontmatter（必需）

```yaml
---
name: skill-name
description: 简短描述。触发条件：关键词1、关键词2。
user-invocable: true  # 子 skill 设为 false
---
```

**字段说明**：
- `name`: skill 标识符（小写 + 连字符）
- `description`: 功能描述 + 触发条件（必须包含）
- `user-invocable`: 是否可被用户直接调用（默认 true）

### 2.2 Body 结构

```markdown
# Skill 标题

## 概述
简短说明 skill 的用途和核心功能。

## 使用场景
- 适用于：...
- 不适用于：...

## 工作流程
[流程图或步骤说明]

## 实现细节
[具体指令]
```

### 2.3 文件大小限制

- **SKILL.md**: < 500 行（建议）
- 超出部分拆分到 `references/`
- 每个 reference 文件 < 300 行（建议）

---

## 三、渐进式加载

### 三层加载机制

1. **Metadata**（始终加载）
   - frontmatter 中的 name + description
   - ~100 词以内

2. **SKILL.md Body**（skill 触发时加载）
   - 核心流程和决策逻辑
   - < 500 行

3. **Bundled Resources**（按需加载）
   - references/ 中的详细文档
   - scripts/ 中的可执行代码
   - 无大小限制

### 何时拆分到 references/

适合拆分的内容：
- API 文档和配置说明
- 详细的格式规范
- 大量示例代码
- 技术背景知识

保留在 SKILL.md 的内容：
- 核心工作流程
- 决策逻辑和分支
- 关键约束和规则

---

## 四、Scripts 使用规范

### 4.1 何时使用脚本

**应该使用脚本**：
- 确定性任务（文件格式转换、数据解析）
- 重复性操作（批量处理、API 调用）
- 性能敏感任务（大文件处理）

**不应该使用脚本**：
- 需要上下文理解的任务
- 创意性工作
- 一次性操作

### 4.2 脚本规范

```python
#!/usr/bin/env python3
"""
脚本功能简述
用法：python script.py <args>
"""

# 依赖检查
try:
    import required_lib
except ImportError:
    print("请安装依赖：pip install required_lib")
    sys.exit(1)

# 清晰的函数和注释
def main():
    """主函数"""
    pass

if __name__ == "__main__":
    main()
```

---

## 五、共享工具库

### 5.1 使用 _shared/

位置：`skills/_shared/`

**何时使用**：
- 多个 skills 需要相同功能
- 通用的 API 封装
- 标准化的工具函数

**如何引用**：
```python
# 在 skill 的脚本中
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "_shared" / "scripts"))
from poe_api import PoeClient
```

### 5.2 可用的共享工具

- `poe_api.py`: Poe API 图片生成
- `whisper_api.py`: Whisper 音频转录
- `file_utils.py`: 文件格式检测和处理

---

## 六、命名规范

### 6.1 Skill 命名
- 格式：`lowercase-with-hyphens`
- 示例：`image-prompt-generator`

### 6.2 子 Skill 命名
- 格式：`parent:sub`
- 示例：`xiaohongshu-replicator:plan`

### 6.3 文件命名
- Python 脚本：`snake_case.py`
- Markdown 文档：`kebab-case.md`
- 配置文件：`kebab-case.json`

---

## 七、质量检查清单

创建或修改 skill 后，确保：

- [ ] frontmatter 包含 name + description + 触发条件
- [ ] SKILL.md < 500 行
- [ ] 通过 `make validate` 校验
- [ ] 在 Claude Code 中实测通过
- [ ] 脚本有错误处理和使用说明
- [ ] 共享功能已提取到 _shared/
- [ ] 文档清晰，无歧义

---

## 八、示例

### 示例 1：简单 Skill（无需拆分）

```
simple-skill/
└── SKILL.md (150 行)
```

### 示例 2：中型 Skill（使用 references）

```
medium-skill/
├── SKILL.md (300 行)
└── references/
    ├── api-guide.md
    └── examples.md
```

### 示例 3：复杂 Skill（完整结构）

```
complex-skill/
├── SKILL.md (400 行)
├── references/
│   ├── workflow.md
│   └── formats.md
├── scripts/
│   ├── process.py
│   └── utils.py
└── memory/
    └── state.json
```

---

**参考资料**：
- 官方 skill-creator: `skills/skill-creator/SKILL.md`
- 重构计划: `docs/plans/2026-03-27-skillsets-refactoring-plan.md`
