#!/usr/bin/env python3
"""
搜索 AI 论文的辅助脚本
支持 arXiv API 和 Semantic Scholar API
增强时效性判断和前沿性评分
"""

import json
import sys
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import Dict, List


def calculate_freshness(published_date: str) -> Dict:
    """计算论文新鲜度和分类标签"""
    try:
        pub_date = datetime.strptime(published_date[:10], "%Y-%m-%d")
        days_ago = (datetime.now() - pub_date).days

        if days_ago <= 30:
            category = "🔥 最新突破"
            freshness_score = 1.0
        elif days_ago <= 90:
            category = "⚡ 近期热点"
            freshness_score = 0.8
        elif days_ago <= 180:
            category = "📈 半年内"
            freshness_score = 0.6
        elif days_ago <= 365:
            category = "📚 一年内"
            freshness_score = 0.4
        else:
            category = "📖 经典方法"
            freshness_score = 0.2

        return {
            "days_ago": days_ago,
            "category": category,
            "freshness_score": freshness_score,
            "published_display": f"{published_date[:10]} ({days_ago}天前)"
        }
    except:
        return {
            "days_ago": 999,
            "category": "❓ 未知",
            "freshness_score": 0.0,
            "published_display": published_date
        }


def calculate_frontier_score(paper: Dict) -> float:
    """计算前沿性评分 (0-100)"""
    freshness = paper.get('freshness_info', {}).get('freshness_score', 0.5)
    citations = paper.get('citation_count', 0)

    # 时效性权重 70%，引用数权重 30%
    time_score = freshness * 70

    # 引用数归一化（对数缩放）
    if citations > 0:
        import math
        citation_score = min(30, math.log10(citations + 1) * 10)
    else:
        citation_score = 0

    return round(time_score + citation_score, 1)


def search_arxiv(query, max_results=5, months=3):
    """搜索 arXiv 论文，默认最近3个月"""
    base_url = "http://export.arxiv.org/api/query?"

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

            published = published_el.text.strip()[:10] if published_el is not None else ''

            paper = {
                'title': ' '.join(title_el.text.strip().split()),
                'abstract': ' '.join(summary_el.text.strip().split()) if summary_el is not None else '',
                'url': id_el.text.strip(),
                'pdf_url': id_el.text.strip().replace('/abs/', '/pdf/') + '.pdf',
                'published': published,
                'authors': [],
                'source': 'arxiv',
                'freshness_info': calculate_freshness(published)
            }

            for author in entry.findall('atom:author', ns):
                name_el = author.find('atom:name', ns)
                if name_el is not None:
                    paper['authors'].append(name_el.text.strip())

            paper['frontier_score'] = calculate_frontier_score(paper)
            papers.append(paper)

        return papers

    except Exception as e:
        print(f"arXiv 搜索失败: {e}", file=sys.stderr)
        return []


def search_semantic_scholar(query, max_results=5, year_from=None):
    """搜索 Semantic Scholar 论文，默认最近1年"""
    base_url = "https://api.semanticscholar.org/graph/v1/paper/search"

    if year_from is None:
        year_from = (datetime.now() - timedelta(days=365)).strftime("%Y")

    params = {
        "query": query,
        "limit": max_results,
        "year": f"{year_from}-",
        "fields": "title,abstract,url,year,authors,citationCount,externalIds,openAccessPdf,publicationDate",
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
            pub_date = item.get('publicationDate', '') or f"{item.get('year', '')}-01-01"

            paper = {
                'title': item.get('title', ''),
                'abstract': item.get('abstract', ''),
                'url': item.get('url', ''),
                'pdf_url': pdf_info.get('url', ''),
                'published': pub_date,
                'authors': [a.get('name', '') for a in (item.get('authors') or [])],
                'citation_count': item.get('citationCount', 0),
                'arxiv_id': arxiv_id,
                'source': 'semantic_scholar',
                'freshness_info': calculate_freshness(pub_date)
            }
            paper['frontier_score'] = calculate_frontier_score(paper)
            papers.append(paper)

        return papers

    except Exception as e:
        print(f"Semantic Scholar 搜索失败: {e}", file=sys.stderr)
        return []


def search_all(query, max_per_source=3, months=3):
    """聚合搜索：arXiv + Semantic Scholar，去重后按前沿性排序"""
    arxiv_papers = search_arxiv(query, max_results=max_per_source, months=months)
    ss_papers = search_semantic_scholar(query, max_results=max_per_source)

    # 按标题去重
    seen = set()
    merged = []
    for p in arxiv_papers + ss_papers:
        key = p['title'].lower().strip()[:50]
        if key not in seen:
            seen.add(key)
            merged.append(p)

    # 按前沿性评分排序
    merged.sort(key=lambda x: x.get('frontier_score', 0), reverse=True)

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
