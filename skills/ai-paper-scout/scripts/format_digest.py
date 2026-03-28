def format_digest(papers, project_name):
    """生成推送消息（Markdown 格式）"""
    if not papers:
        return f"# {project_name} - 本周无新推荐论文"

    content = f"# {project_name} - AI 论文推荐\n\n"
    content += f"共 {len(papers)} 篇论文\n\n"

    for i, paper in enumerate(papers, 1):
        content += f"## {i}. {paper['title']}\n\n"
        content += f"**评分**: {paper.get('score', 0)}/100\n\n"

        if paper.get('reason'):
            content += f"**推荐理由**: {paper['reason']}\n\n"

        if paper.get('github'):
            content += f"**代码**: {paper['github']['url']}\n\n"

        content += f"**PDF**: {paper.get('pdf_url', 'N/A')}\n\n"
        content += "---\n\n"

    return content
