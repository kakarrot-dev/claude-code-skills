#!/usr/bin/env python3
"""
搜索 AI 论文的辅助脚本
支持 arXiv API 搜索
"""

import json
import sys
import urllib.request
import urllib.parse
from datetime import datetime, timedelta

def search_arxiv(query, max_results=3):
    """搜索 arXiv 论文"""
    base_url = "http://export.arxiv.org/api/query?"

    # 最近 6 个月
    six_months_ago = (datetime.now() - timedelta(days=180)).strftime("%Y%m%d")

    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending"
    }

    url = base_url + urllib.parse.urlencode(params)

    try:
        with urllib.request.urlopen(url) as response:
            data = response.read().decode('utf-8')

        # 简单解析 XML
        papers = []
        entries = data.split('<entry>')

        for entry in entries[1:]:  # 跳过第一个（header）
            paper = {}

            # 提取标题
            if '<title>' in entry:
                title = entry.split('<title>')[1].split('</title>')[0].strip()
                paper['title'] = title.replace('\n', ' ')

            # 提取摘要
            if '<summary>' in entry:
                summary = entry.split('<summary>')[1].split('</summary>')[0].strip()
                paper['abstract'] = summary.replace('\n', ' ')

            # 提取链接
            if '<id>' in entry:
                paper['url'] = entry.split('<id>')[1].split('</id>')[0].strip()
                paper['pdf_url'] = paper['url'].replace('/abs/', '/pdf/') + '.pdf'

            # 提取发表时间
            if '<published>' in entry:
                paper['published'] = entry.split('<published>')[1].split('</published>')[0].strip()[:10]

            # 提取作者
            authors = []
            author_entries = entry.split('<author>')
            for author_entry in author_entries[1:]:
                if '<name>' in author_entry:
                    name = author_entry.split('<name>')[1].split('</name>')[0].strip()
                    authors.append(name)
            paper['authors'] = authors

            if paper:
                papers.append(paper)

        return papers

    except Exception as e:
        print(f"arXiv 搜索失败: {e}", file=sys.stderr)
        return []

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python search_papers.py <关键词>")
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    papers = search_arxiv(query)
    print(json.dumps(papers, ensure_ascii=False, indent=2))
