import anthropic
from pathlib import Path

def translate_content(text, api_key):
    """使用 Claude Haiku 翻译为简体中文"""
    client = anthropic.Anthropic(api_key=api_key)

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=2000,
        messages=[{
            "role": "user",
            "content": f"将以下内容翻译为简体中文，保留专有名词（Transformer、BERT等）：\n\n{text}"
        }]
    )

    return response.content[0].text.strip()

def generate_markdown(paper, output_dir, translate_fn=None):
    """生成英文和中文 Markdown 文档"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    arxiv_id = paper.get('arxiv_id', 'unknown')
    title_slug = paper['title'][:50].replace(' ', '-').replace('/', '-')

    # 英文版
    github_section = ""
    if paper.get('github'):
        gh = paper['github']
        github_section = f"\n**GitHub**: [{gh['url']}]({gh['url']}) ⭐ {gh['stars']}\n"

    score_breakdown = paper.get('score_breakdown', {})
    score_detail = f"""**Score**: {paper.get('score', 0)}/100
- Relevance: {score_breakdown.get('relevance', 0)}/40
- Code: {score_breakdown.get('code', 0)}/30
- Quality: {score_breakdown.get('quality', 0)}/20
- Timeliness: {score_breakdown.get('time', 0)}/10"""

    reason_section = ""
    if paper.get('reason'):
        reason_section = f"\n**Why Recommended**: {paper['reason']}\n"

    en_content = f"""# {paper['title']}

**Authors**: {', '.join(paper.get('authors', [])[:3])}

**Published**: {paper.get('published', 'N/A')}

**arXiv ID**: {arxiv_id}

**PDF**: {paper.get('pdf_url', 'N/A')}
{github_section}
{score_detail}
{reason_section}
## Abstract

{paper.get('abstract', 'N/A')}
"""

    en_file = output_path / f"{arxiv_id}-en.md"
    en_file.write_text(en_content, encoding='utf-8')

    # 中文版
    if translate_fn:
        cn_title = translate_fn(paper['title'])
        cn_abstract = translate_fn(paper.get('abstract', '')[:500])

        cn_github = ""
        if paper.get('github'):
            gh = paper['github']
            cn_github = f"\n**代码仓库**: [{gh['url']}]({gh['url']}) ⭐ {gh['stars']}\n"

        cn_content = f"""# {cn_title}

**作者**: {', '.join(paper.get('authors', [])[:3])}

**发布时间**: {paper.get('published', 'N/A')}

**arXiv ID**: {arxiv_id}

**PDF**: {paper.get('pdf_url', 'N/A')}
{cn_github}
{score_detail}

## 摘要

{cn_abstract}
"""

        cn_file = output_path / f"{arxiv_id}-cn.md"
        cn_file.write_text(cn_content, encoding='utf-8')

    return str(en_file)
