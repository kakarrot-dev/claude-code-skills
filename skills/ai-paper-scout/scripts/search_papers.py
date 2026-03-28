import requests
import feedparser
from datetime import datetime, timedelta
from dateutil import parser as date_parser
import Levenshtein
import re
import time

def search_arxiv(keywords, months_back=6, max_results=10):
    """搜索 arXiv 论文"""
    query = "+".join(keywords.split())
    date_from = (datetime.now() - timedelta(days=months_back * 30)).strftime("%Y%m%d")

    url = f"http://export.arxiv.org/api/query?search_query=all:{query}&start=0&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"

    feed = feedparser.parse(url)
    papers = []

    for entry in feed.entries:
        pub_date = date_parser.parse(entry.published)
        cutoff = datetime.now(pub_date.tzinfo) - timedelta(days=months_back * 30)
        if pub_date < cutoff:
            continue

        papers.append({
            "title": entry.title,
            "authors": [a.name for a in entry.authors],
            "abstract": entry.summary,
            "arxiv_id": entry.id.split("/")[-1],
            "pdf_url": entry.id.replace("abs", "pdf"),
            "published": pub_date.isoformat(),
            "source": "arxiv"
        })

    return papers

def search_semantic_scholar(keywords, max_results=10):
    """搜索 Semantic Scholar"""
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": keywords,
        "limit": max_results,
        "fields": "title,authors,abstract,citationCount,influentialCitationCount,year,externalIds"
    }

    resp = requests.get(url, params=params)
    if resp.status_code != 200:
        return []

    papers = []
    for item in resp.json().get("data", []):
        papers.append({
            "title": item.get("title"),
            "authors": [a["name"] for a in item.get("authors", [])],
            "abstract": item.get("abstract", ""),
            "arxiv_id": item.get("externalIds", {}).get("ArXiv"),
            "doi": item.get("externalIds", {}).get("DOI"),
            "citation_count": item.get("citationCount", 0),
            "influential_citations": item.get("influentialCitationCount", 0),
            "year": item.get("year"),
            "source": "semantic_scholar"
        })

    return papers

def deduplicate_papers(papers):
    """基于 arXiv ID / DOI / 标题相似度去重"""
    seen = set()
    unique = []

    for paper in papers:
        if paper.get("arxiv_id"):
            key = f"arxiv:{paper['arxiv_id']}"
            if key in seen:
                continue
            seen.add(key)
        elif paper.get("doi"):
            key = f"doi:{paper['doi']}"
            if key in seen:
                continue
            seen.add(key)
        else:
            title = paper.get("title", "").lower()
            is_duplicate = False
            for existing in unique:
                if Levenshtein.ratio(title, existing.get("title", "").lower()) > 0.85:
                    is_duplicate = True
                    break
            if is_duplicate:
                continue

        unique.append(paper)

    return unique

def search_github_repo(paper, github_token=None):
    """搜索论文对应的 GitHub 代码仓库"""
    headers = {"Authorization": f"token {github_token}"} if github_token else {}

    # 优先使用 arXiv ID
    if paper.get("arxiv_id"):
        query = paper["arxiv_id"]
    else:
        # 预处理标题：移除特殊字符，取前5个关键词
        title = re.sub(r'[^\w\s]', '', paper["title"])
        words = title.split()[:5]
        query = " ".join(words)

    url = "https://api.github.com/search/repositories"
    params = {"q": query, "sort": "stars", "per_page": 3}

    try:
        resp = requests.get(url, headers=headers, params=params, timeout=10)
        if resp.status_code != 200:
            return None

        for repo in resp.json().get("items", []):
            if repo["stargazers_count"] < 50:
                continue

            # 检查 README 相似度
            readme_url = f"https://api.github.com/repos/{repo['full_name']}/readme"
            readme_resp = requests.get(readme_url, headers=headers, timeout=10)
            if readme_resp.status_code == 200:
                readme = readme_resp.json().get("content", "")
                if paper["title"][:30].lower() in readme.lower():
                    return {
                        "url": repo["html_url"],
                        "stars": repo["stargazers_count"],
                        "description": repo.get("description", "")
                    }

        time.sleep(1)  # 避免限流
    except Exception:
        pass

    return None
