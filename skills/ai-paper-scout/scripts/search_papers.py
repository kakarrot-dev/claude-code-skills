import requests
import feedparser
from datetime import datetime, timedelta
from dateutil import parser as date_parser
import Levenshtein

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
