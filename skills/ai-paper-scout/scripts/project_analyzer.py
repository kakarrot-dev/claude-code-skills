#!/usr/bin/env python3
import json
from pathlib import Path
import anthropic


def read_project_docs(project_root):
    """读取项目核心文档"""
    project_path = Path(project_root)
    docs = []

    # 优先级列表
    priority_files = [
        'README.md',
        'CLAUDE.md',
        '.claude/CLAUDE.md',
        'package.json',
        'pyproject.toml',
        'Cargo.toml',
    ]

    for filename in priority_files:
        file_path = project_path / filename
        if file_path.exists():
            try:
                content = file_path.read_text(encoding='utf-8')
                docs.append(f"## {filename}\n\n{content[:2000]}")  # 限制长度
            except:
                pass

    return "\n\n".join(docs) if docs else "No documentation found"


def analyze_project(project_root, api_key):
    """分析项目，提炼痛点/需求/关键词"""
    docs = read_project_docs(project_root)

    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""分析项目文档，提炼关键信息。

项目文档：
{docs}

请输出 JSON 格式（不要markdown代码块）：
{{
  "pain_points": ["痛点1", "痛点2", "痛点3"],
  "requirements": ["需求1", "需求2", "需求3"],
  "keywords": ["关键词1", "关键词2", "关键词3", "关键词4", "关键词5"],
  "context": "项目简介（200-500字，描述项目目标、技术栈、核心功能）"
}}

要求：
- pain_points: 项目面临的技术挑战或问题
- requirements: 项目的功能需求或目标
- keywords: 技术关键词，用于搜索相关论文
- context: 简洁的项目背景描述
"""

    response = client.messages.create(
        model="claude-opus-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    text = response.content[0].text.strip()

    # 移除可能的 markdown 代码块标记
    if text.startswith('```'):
        text = text.split('\n', 1)[1]
    if text.endswith('```'):
        text = text.rsplit('\n', 1)[0]

    return json.loads(text)
