#!/usr/bin/env python3
import anthropic
from pathlib import Path


def translate_text(text, api_key):
    """翻译英文为中文"""
    client = anthropic.Anthropic(api_key=api_key)

    # 分段翻译（避免超长文本）
    max_chunk = 8000
    if len(text) > max_chunk:
        chunks = [text[i:i+max_chunk] for i in range(0, len(text), max_chunk)]
        translated = []
        for chunk in chunks:
            result = _translate_chunk(client, chunk)
            translated.append(result)
        return '\n\n'.join(translated)
    else:
        return _translate_chunk(client, text)


def _translate_chunk(client, text):
    """翻译单个文本块"""
    response = client.messages.create(
        model="claude-opus-4-20250514",
        max_tokens=4000,
        messages=[{
            "role": "user",
            "content": f"将以下英文翻译为中文，保持专业术语准确：\n\n{text}"
        }]
    )
    return response.content[0].text.strip()


def generate_landing_analysis(paper, project_context, api_key):
    """生成落地分析"""
    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""基于论文和项目背景，生成落地分析。

项目背景：
{project_context}

论文标题：{paper['title']}
论文摘要：{paper.get('abstract', '')[:1000]}

请生成落地分析（markdown格式）：

## 与项目的关联
（分析论文如何解决项目痛点，2-3点）

## 可落地的功能
（具体功能点 + 预期收益，2-3点）

## 实施路径
### Phase 1: （阶段名）（时间估算）
- 任务1
- 任务2

### Phase 2: （阶段名）（时间估算）
- 任务1
- 任务2

## 技术风险
（风险 + 应对方案，1-2点）

## 预期收益
（量化收益，1-2点）
"""

    response = client.messages.create(
        model="claude-opus-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text.strip()


def generate_three_documents(paper, project_context, output_dir, api_key):
    """生成三份文档：英文/中文/落地

    Returns:
        dict: {'en': path, 'cn': path, 'landing': path}
    """
    # 翻译标题
    cn_title = translate_text(paper['title'], api_key)
    cn_title_clean = cn_title[:50].replace('/', '-').replace(':', '-').replace('*', '')

    # 创建文件夹
    paper_dir = Path(output_dir) / cn_title_clean
    paper_dir.mkdir(parents=True, exist_ok=True)

    # 1. 英文原文
    en_path = paper_dir / f"{cn_title_clean}-en.md"
    en_content = _generate_en_doc(paper)
    en_path.write_text(en_content, encoding='utf-8')

    # 2. 中文翻译
    cn_path = paper_dir / f"{cn_title_clean}-cn.md"
    cn_content = _generate_cn_doc(paper, cn_title, api_key)
    cn_path.write_text(cn_content, encoding='utf-8')

    # 3. 落地分析
    landing_path = paper_dir / f"{cn_title_clean}-落地.md"
    landing_content = _generate_landing_doc(paper, cn_title, project_context, api_key)
    landing_path.write_text(landing_content, encoding='utf-8')

    return {
        'en': str(en_path),
        'cn': str(cn_path),
        'landing': str(landing_path)
    }


def _generate_en_doc(paper):
    """生成英文原文文档"""
    score_breakdown = paper.get('score_breakdown', {})

    content = f"""# {paper['title']}

**Authors**: {', '.join(paper.get('authors', [])[:3])}
**Published**: {paper.get('published', 'N/A')}
**arXiv ID**: {paper.get('arxiv_id', 'N/A')}
**PDF**: {paper.get('pdf_url', 'N/A')}
**Score**: {paper.get('score', 0)}/100
  - Relevance: {score_breakdown.get('relevance', 0)}/50
  - Quality: {score_breakdown.get('quality', 0)}/30
  - Timeliness: {score_breakdown.get('time', 0)}/20

## Abstract

{paper.get('abstract', 'N/A')}

## Full Text

{paper.get('fulltext', 'N/A')}
"""
    return content


def _generate_cn_doc(paper, cn_title, api_key):
    """生成中文翻译文档"""
    # 翻译摘要和正文
    cn_abstract = translate_text(paper.get('abstract', ''), api_key)
    cn_fulltext = translate_text(paper.get('fulltext', ''), api_key)

    content = f"""# {cn_title}

**作者**: {', '.join(paper.get('authors', [])[:3])}
**发布时间**: {paper.get('published', 'N/A')}
**arXiv ID**: {paper.get('arxiv_id', 'N/A')}
**评分**: {paper.get('score', 0)}/100

## 摘要

{cn_abstract}

## 正文

{cn_fulltext}
"""
    return content


def _generate_landing_doc(paper, cn_title, project_context, api_key):
    """生成落地分析文档"""
    landing_analysis = generate_landing_analysis(paper, project_context, api_key)

    content = f"""# {cn_title} - 落地分析

{landing_analysis}
"""
    return content
