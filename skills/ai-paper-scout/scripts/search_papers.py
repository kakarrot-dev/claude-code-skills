import requests
import feedparser
from datetime import datetime, timedelta
from dateutil import parser as date_parser
import Levenshtein
import re
import time
from functools import wraps
from concurrent.futures import ThreadPoolExecutor, as_completed

def retry_with_timeout(max_retries=3, timeout=15, fallback_result=None):
    """装饰器：添加超时、重试、降级"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except requests.Timeout:
                    if attempt == max_retries - 1:
                        print(f"  ⚠️  {func.__name__} 超时，跳过")
                        return fallback_result if fallback_result is not None else []
                    time.sleep(1)
                except Exception as e:
                    if attempt == max_retries - 1:
                        print(f"  ⚠️  {func.__name__} 失败: {str(e)[:50]}")
                        return fallback_result if fallback_result is not None else []
                    time.sleep(1)
            return fallback_result if fallback_result is not None else []
        return wrapper
    return decorator

@retry_with_timeout(max_retries=3, timeout=15, fallback_result=[])
def search_arxiv(keywords, months_back=6, max_results=10):
    """搜索 arXiv 论文"""
    query = "+".join(keywords.split())
    date_from = (datetime.now() - timedelta(days=months_back * 30)).strftime("%Y%m%d")

    url = f"http://export.arxiv.org/api/query?search_query=all:{query}&start=0&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"

    feed = feedparser.parse(url)
    papers = []

    for entry in feed.entries:
        if not hasattr(entry, 'published'):
            continue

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

@retry_with_timeout(max_retries=3, timeout=15, fallback_result=[])
def search_semantic_scholar(keywords, max_results=10):
    """搜索 Semantic Scholar"""
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": keywords,
        "limit": max_results,
        "fields": "title,authors,abstract,citationCount,influentialCitationCount,year,externalIds"
    }

    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()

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

@retry_with_timeout(max_retries=3, timeout=15, fallback_result=[])
def search_openalex(keywords, max_results=10):
    """搜索 OpenAlex（开放学术图谱）"""
    url = "https://api.openalex.org/works"
    params = {
        "search": keywords,
        "per_page": max_results,
        "sort": "publication_date:desc",
        "filter": "type:article"
    }

    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()

    papers = []
    for item in resp.json().get("results", []):
        arxiv_id = None
        for id_obj in item.get("ids", {}).values():
            if isinstance(id_obj, str) and "arxiv" in id_obj.lower():
                arxiv_id = id_obj.split("/")[-1]

        papers.append({
            "title": item.get("title"),
            "authors": [a.get("author", {}).get("display_name") for a in item.get("authorships", [])],
            "abstract": item.get("abstract_inverted_index", ""),
            "arxiv_id": arxiv_id,
            "doi": item.get("doi", "").replace("https://doi.org/", ""),
            "citation_count": item.get("cited_by_count", 0),
            "published": item.get("publication_date"),
            "source": "openalex"
        })

    return papers

@retry_with_timeout(max_retries=3, timeout=15, fallback_result=[])
def search_core(keywords, max_results=10):
    """搜索 CORE（开放获取论文）"""
    url = "https://api.core.ac.uk/v3/search/works"
    params = {
        "q": keywords,
        "limit": max_results
    }

    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()

    papers = []
    for item in resp.json().get("results", []):
        papers.append({
            "title": item.get("title"),
            "authors": [a.get("name") for a in item.get("authors", [])],
            "abstract": item.get("abstract", ""),
            "arxiv_id": None,
            "doi": item.get("doi"),
            "citation_count": 0,
            "published": item.get("publishedDate"),
            "source": "core"
        })

    return papers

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

def search_all_parallel(keywords, max_results=10):
    """并行搜索所有数据源"""
    sources = [
        ("arXiv", lambda: search_arxiv(keywords, max_results=max_results)),
        ("Semantic Scholar", lambda: search_semantic_scholar(keywords, max_results=max_results)),
        ("OpenAlex", lambda: search_openalex(keywords, max_results=max_results)),
        ("CORE", lambda: search_core(keywords, max_results=max_results))
    ]

    all_papers = []
    with ThreadPoolExecutor(max_workers=4) as executor:
        future_to_source = {executor.submit(func): name for name, func in sources}

        for future in as_completed(future_to_source):
            source_name = future_to_source[future]
            try:
                papers = future.result()
                print(f"  ✅ {source_name}: {len(papers)} 篇")
                all_papers.extend(papers)
            except Exception as e:
                print(f"  ⚠️  {source_name} 失败: {str(e)[:50]}")

    return all_papers

