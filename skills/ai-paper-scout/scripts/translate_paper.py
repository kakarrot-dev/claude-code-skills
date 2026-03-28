from pathlib import Path
from extract_pdf import get_paper_fulltext


def generate_markdown(paper, output_dir, config=None, include_fulltext=True):
    """生成英文 Markdown 文档（不翻译）"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    arxiv_id = paper.get('arxiv_id', 'unknown')

    # 提取 PDF 全文
    fulltext = None
    if include_fulltext:
        print(f"  📄 提取 PDF 全文...")
        fulltext = get_paper_fulltext(paper, max_pages=None)

    # 清理标题用于文件名
    title_slug = paper['title'][:50].replace('/', '-').replace(':', '-')

    # 构建内容
    github_section = ""
    if paper.get('github'):
        gh = paper['github']
        github_section = f"\n**GitHub**: [{gh['url']}]({gh['url']}) ⭐ {gh['stars']}\n"

    score_breakdown = paper.get('score_breakdown', {})
    score_detail = f"""**Score**: {paper.get('score', 0)}/100
- Relevance: {score_breakdown.get('relevance', 0)}/50
- Quality: {score_breakdown.get('quality', 0)}/30
- Timeliness: {score_breakdown.get('time', 0)}/20"""

    reason_section = ""
    if paper.get('reason'):
        reason_section = f"\n**Why Recommended**: {paper['reason']}\n"

    fulltext_section = ""
    if fulltext:
        fulltext_section = f"\n## Full Text\n\n{fulltext}\n"

    content = f"""# {paper['title']}

**Authors**: {', '.join(paper.get('authors', [])[:3])}

**Published**: {paper.get('published', 'N/A')}

**arXiv ID**: {arxiv_id}

**PDF**: {paper.get('pdf_url', 'N/A')}
{github_section}
{score_detail}
{reason_section}
## Abstract

{paper.get('abstract', 'N/A')}
{fulltext_section}
"""

    file_path = output_path / f"{title_slug}.md"
    file_path.write_text(content, encoding='utf-8')

    return str(file_path)
    # 清理换行符和多余空格
    cn_title = ' '.join(cn_title.split())
    # 清理文件名非法字符
    title_slug = cn_title[:50].replace('/', '-').replace('\\', '-').replace(':', '-').replace('*', '-').replace('?', '-').replace('"', '-').replace('<', '-').replace('>', '-').replace('|', '-')

    # 英文版
    github_section = ""
    if paper.get('github'):
        gh = paper['github']
        github_section = f"\n**GitHub**: [{gh['url']}]({gh['url']}) ⭐ {gh['stars']}\n"

    score_breakdown = paper.get('score_breakdown', {})
    score_detail = f"""**Score**: {paper.get('score', 0)}/100
- Relevance: {score_breakdown.get('relevance', 0)}/50
- Quality: {score_breakdown.get('quality', 0)}/30
- Timeliness: {score_breakdown.get('time', 0)}/20"""

    reason_section = ""
    if paper.get('reason'):
        reason_section = f"\n**Why Recommended**: {paper['reason']}\n"

    # 构建英文内容
    fulltext_section = ""
    if fulltext:
        fulltext_section = f"\n## Full Text\n\n{fulltext}\n"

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
{fulltext_section}
"""

    en_file = output_path / f"{title_slug}-en.md"
    en_file.write_text(en_content, encoding='utf-8')

    # 中文版
    if translator:
        cn_abstract = translator.translate(paper.get('abstract', ''))

        # 翻译全文（如果有）
        cn_fulltext = ""
        if fulltext:
            print(f"  🌐 翻译全文...")
            cn_fulltext = translator.translate_long_text(fulltext)
            cn_fulltext = f"\n## 论文全文\n\n{cn_fulltext}\n"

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
{cn_fulltext}
"""

        cn_file = output_path / f"{title_slug}-cn.md"
        cn_file.write_text(cn_content, encoding='utf-8')

    return str(en_file)
