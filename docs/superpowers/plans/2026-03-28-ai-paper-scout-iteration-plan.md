# AI Paper Scout 迭代实施计划

**日期**: 2026-03-28
**设计文档**: [2026-03-28-ai-paper-scout-iteration-design.md](../specs/2026-03-28-ai-paper-scout-iteration-design.md)

## 概述

实施智能项目分析、严格相关性过滤、正文完整性验证和三文档输出功能。

## 实施步骤

### Step 1: 创建项目分析模块

**文件**: `skills/ai-paper-scout/scripts/project_analyzer.py`

**任务**:
- 读取项目文档（README.md, CLAUDE.md, package.json 等）
- 调用 LLM 提炼痛点/需求/关键词
- 生成项目上下文摘要

**输出**:
```python
def analyze_project(project_root, api_key):
    """分析项目，返回痛点/需求/关键词/上下文"""
    pass

def read_project_docs(project_root):
    """读取项目核心文档"""
    pass
```

**验收**: 能正确提取项目信息并返回 JSON 格式结果

---

### Step 2: 实现记忆管理

**文件**: `skills/ai-paper-scout/memory/project_analysis.json`

**任务**:
- 创建记忆文件结构
- 实现保存/读取/比对逻辑

**输出**:
```python
def save_analysis(project_name, analysis):
    """保存分析结果到记忆"""
    pass

def load_analysis(project_name):
    """读取历史分析"""
    pass

def compare_analysis(old, new):
    """比对两次分析是否一致"""
    pass
```

**验收**: 记忆能正确保存和比对

---

### Step 3: 增强正文验证

**文件**: `skills/ai-paper-scout/scripts/extract_pdf.py`

**任务**:
- 添加 `validate_fulltext()` 函数
- 检查正文长度、乱码率

**改动**:
```python
def validate_fulltext(fulltext, min_length=1000):
    """验证正文完整性

    Returns:
        (bool, str): (是否通过, 原因)
    """
    if not fulltext:
        return False, "下载失败"

    if len(fulltext) < min_length:
        return False, f"正文过短({len(fulltext)}字)"

    # 检查乱码
    ascii_ratio = sum(c.isascii() for c in fulltext) / len(fulltext)
    if ascii_ratio < 0.5:
        return False, "疑似乱码"

    return True, "验证通过"
```

**验收**: 能正确过滤无效正文

---

### Step 4: 优化相关性评分

**文件**: `skills/ai-paper-scout/scripts/score_papers.py`

**任务**:
- 修改 `score_paper()` 函数，接收 `project_context` 参数
- 更新评分提示词，加入项目背景

**改动**:
```python
def score_paper(paper, api_key, project_context, github_repo=None):
    """4维度打分（加入项目上下文）"""

    # 相关性评分（带项目上下文）
    relevance = score_relevance_with_context(
        paper, project_context, api_key
    )

    # ... 其他维度不变
```

**验收**: 评分时能考虑项目上下文

---

### Step 5: 实现三文档生成

**文件**: `skills/ai-paper-scout/scripts/document_generator.py`（新建）

**任务**:
- 生成英文原文（-en.md）
- 翻译并生成中文版（-cn.md）
- 生成落地分析（-落地.md）

**输出**:
```python
def generate_three_documents(paper, project_context, output_dir, api_key):
    """生成三份文档

    Returns:
        {
            'en': 'path/to/en.md',
            'cn': 'path/to/cn.md',
            'landing': 'path/to/落地.md'
        }
    """
    pass
```

**验收**: 每篇论文生成 3 份完整文档

---

### Step 6: 重构主流程

**文件**: `skills/ai-paper-scout/scripts/main.py`

**任务**:
- 整合项目分析、记忆比对、正文验证、三文档生成
- 更新命令行参数和输出格式

**新流程**:
```python
1. 项目分析 → 用户确认 → 记忆保存
2. 搜索论文 → 去重
3. 验证正文（下载PDF + 完整性检查）
4. 深度评分（带项目上下文）
5. 过滤（总分≥60 且 相关性≥35）
6. 生成三文档
```

**验收**: 完整流程能正常运行

---

### Step 7: 更新 SKILL.md

**文件**: `skills/ai-paper-scout/SKILL.md`

**任务**:
- 更新工作流程说明
- 更新输出结构说明
- 添加记忆功能说明

**验收**: 文档准确反映新功能

---

## 关键文件清单

| 文件 | 类型 | 说明 |
|------|------|------|
| `scripts/project_analyzer.py` | 新建 | 项目分析模块 |
| `scripts/document_generator.py` | 新建 | 三文档生成模块 |
| `memory/project_analysis.json` | 新建 | 记忆存储 |
| `scripts/extract_pdf.py` | 修改 | 增加正文验证 |
| `scripts/score_papers.py` | 修改 | 增加项目上下文 |
| `scripts/main.py` | 重构 | 整合新流程 |
| `SKILL.md` | 更新 | 更新文档 |

---

## 验收标准

### 功能验收

- [ ] 项目分析能提取痛点/需求/关键词
- [ ] 用户确认机制正常工作
- [ ] 记忆比对能识别一致性
- [ ] 正文验证能过滤无效论文
- [ ] 相关性评分考虑项目上下文
- [ ] 每篇论文生成 3 份文档
- [ ] 文档结构符合设计规范

### 质量验收

- [ ] 推荐论文相关性 ≥ 80%
- [ ] 所有文档包含完整正文
- [ ] 单次推荐 5-15 篇论文

---

## 依赖和配置

**Python 依赖**:
- anthropic（已有）
- PyMuPDF（已有）
- requests（已有）

**配置项**:
- `min_fulltext_length`: 1000（可配置）
- `min_relevance_score`: 35（可配置）
- `min_total_score`: 60（已有）

---

## 风险提示

1. **LLM 成本**: 每篇论文需要多次 LLM 调用（分析+翻译+落地），注意成本控制
2. **PDF 下载**: 部分论文可能下载失败，需要容错处理
3. **翻译质量**: 长文本翻译可能不稳定，建议分段处理
