#!/usr/bin/env python3
"""
搜索 AI 论文的辅助脚本
支持 arXiv API 和 Semantic Scholar API
"""

import json
import sys
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta


def search_arxiv(query, max_results=5, months=6):
    """搜索 arXiv 论文，支持真实日期过滤"""
    base_url = "http://export.arxiv.org/api/query?"

    # 日期过滤：通过 submittedDate 范围限制
    date_from = (datetime.now() - timedelta(days=months * 30)).strftime("%Y%m%d")
    date_to = datetime.now().strftime("%Y%m%d")
    date_filter = f" AND submittedDate:[{date_from} TO {date_to}]"

    params = {
        "search_query": f"all:{query}{date_filter}",
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending"
    }

    url = base_url + urllib.parse.urlencode(params)

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ai-paper-scout/1.0"})
        with urllib.request.urlopen(req, timeout=30) as response:
            data = response.read().decode('utf-8')

        root = ET.fromstring(data)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}

        papers = []
        for entry in root.findall('atom:entry', ns):
            title_el = entry.find('atom:title', ns)
            summary_el = entry.find('atom:summary', ns)
            id_el = entry.find('atom:id', ns)
            published_el = entry.find('atom:published', ns)

            if title_el is None or id_el is None:
                continue

            paper = {
                'title': ' '.join(title_el.text.strip().split()),
                'abstract': ' '.join(summary_el.text.strip().split()) if summary_el is not None else '',
                'url': id_el.text.strip(),
                'pdf_url': id_el.text.strip().replace('/abs/', '/pdf/') + '.pdf',
                'published': published_el.text.strip()[:10] if published_el is not None else '',
                'authors': [],
                'source': 'arxiv'
            }

            for author in entry.findall('atom:author', ns):
                name_el = author.find('atom:name', ns)
                if name_el is not None:
                    paper['authors'].append(name_el.text.strip())

            papers.append(paper)

        return papers

    except Exception as e:
        print(f"arXiv 搜索失败: {e}", file=sys.stderr)
        return []


def search_semantic_scholar(query, max_results=5, year_from=None):
    """搜索 Semantic Scholar 论文（免费 API，无需 key）"""
    base_url = "https://api.semanticscholar.org/graph/v1/paper/search"

    if year_from is None:
        year_from = (datetime.now() - timedelta(days=180)).strftime("%Y")

    params = {
        "query": query,
        "limit": max_results,
        "year": f"{year_from}-",
        "fields": "title,abstract,url,year,authors,citationCount,externalIds,openAccessPdf",
        "sort": "citationCount:desc"
    }

    url = f"{base_url}?{urllib.parse.urlencode(params)}"

    try:
        req = urllib.request.Request(url, headers={
            "User-Agent": "ai-paper-scout/1.0",
            "Accept": "application/json"
        })
        with urllib.request.urlopen(req, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))

        papers = []
        for item in data.get('data', []):
            arxiv_id = (item.get('externalIds') or {}).get('ArXiv', '')
            pdf_info = item.get('openAccessPdf') or {}

            paper = {
                'title': item.get('title', ''),
                'abstract': item.get('abstract', ''),
                'url': item.get('url', ''),
                'pdf_url': pdf_info.get('url', ''),
                'published': str(item.get('year', '')),
                'authors': [a.get('name', '') for a in (item.get('authors') or [])],
                'citation_count': item.get('citationCount', 0),
                'arxiv_id': arxiv_id,
                'source': 'semantic_scholar'
            }
            papers.append(paper)

        return papers

    except Exception as e:
        print(f"Semantic Scholar 搜索失败: {e}", file=sys.stderr)
        return []


def search_all(query, max_per_source=3, months=6):
    """聚合搜索：arXiv + Semantic Scholar，去重后返回"""
    arxiv_papers = search_arxiv(query, max_results=max_per_source, months=months)
    ss_papers = search_semantic_scholar(query, max_results=max_per_source)

    # 按标题去重（取小写前 50 字符作为 key）
    seen = set()
    merged = []
    for p in arxiv_papers + ss_papers:
        key = p['title'].lower().strip()[:50]
        if key not in seen:
            seen.add(key)
            merged.append(p)

    return merged


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python search_papers.py <关键词> [--source arxiv|ss|all]")
        sys.exit(1)

    # 解析参数
    source = "all"
    args = []
    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == "--source" and i + 1 < len(sys.argv):
            source = sys.argv[i + 1]
            i += 2
        else:
            args.append(sys.argv[i])
            i += 1

    query = " ".join(args)

    if source == "arxiv":
        papers = search_arxiv(query)
    elif source == "ss":
        papers = search_semantic_scholar(query)
    else:
        papers = search_all(query)

    print(json.dumps(papers, ensure_ascii=False, indent=2))
