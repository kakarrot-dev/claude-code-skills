# 论文搜索策略补充

SKILL.md 已包含搜索流程概述，本文档提供脚本用法和高级技巧。

## 脚本用法

### search_papers.py

```bash
# 聚合搜索（arXiv + Semantic Scholar 去重）
python search_papers.py "transformer optimization" --source all

# 仅 arXiv
python search_papers.py "RAG retrieval" --source arxiv

# 仅 Semantic Scholar（按引用数排序）
python search_papers.py "recommendation cold start" --source ss
```

返回字段：`title`, `abstract`, `url`, `pdf_url`, `published`, `authors`, `source`
Semantic Scholar 额外返回：`citation_count`, `arxiv_id`

### analyze_project.py

```bash
python analyze_project.py /path/to/project
```

支持的依赖文件：package.json、requirements.txt、pyproject.toml、setup.py、go.mod、Cargo.toml、pom.xml、build.gradle(.kts)、composer.json、Gemfile

### paper_memory.py

```bash
# 查看项目已生成的论文
python paper_memory.py list /path/to/project
```

记忆存储位置：`~/.claude/memory/ai-paper-scout/{project_hash}.json`

## 关键词组合技巧

好的搜索需要 3-5 组关键词，覆盖不同角度：

| 类型 | 模式 | 示例 |
|------|------|------|
| 技术栈 + 优化 | `{框架} optimization/acceleration` | `pytorch inference optimization` |
| 问题 + 方案 | `{瓶颈} reduction/solution` | `latency reduction LLM serving` |
| 领域 + 方法 | `{产品类型} {AI 技术}` | `chatbot retrieval augmented generation` |
| 组合 | `{技术栈} {问题} {方法}` | `transformer cold start few-shot` |

技巧：
- 用英文关键词搜索覆盖面更广
- 加 "2024" 或 "2025" 可进一步过滤时效性
- Semantic Scholar 按引用数排序适合找经典方法，arXiv 按日期排序适合找最新进展

## Papers with Code / Hugging Face

这两个源没有稳定 API，通过 WebSearch + WebFetch 获取：

```
WebSearch: "site:paperswithcode.com {关键词}"
WebSearch: "site:huggingface.co/papers {关键词}"
```

从搜索结果中提取论文标题、链接、GitHub star 数（PwC）或 Space demo 链接（HF）。
