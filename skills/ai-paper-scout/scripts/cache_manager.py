import json
from pathlib import Path
from datetime import datetime, timedelta

def load_cache(project_name):
    """加载推荐缓存"""
    cache_file = Path(__file__).parent.parent / "memory" / f"{project_name}_recommended.json"
    if cache_file.exists():
        return json.load(open(cache_file))
    return {"papers": [], "last_updated": None}

def save_cache(project_name, cache):
    """保存推荐缓存"""
    cache_file = Path(__file__).parent.parent / "memory" / f"{project_name}_recommended.json"
    cache_file.parent.mkdir(exist_ok=True)
    cache['last_updated'] = datetime.now().isoformat()
    cache_file.write_text(json.dumps(cache, indent=2))

def is_recommended(paper, cache):
    """检查论文是否已推荐"""
    arxiv_id = paper.get('arxiv_id')
    if arxiv_id:
        return arxiv_id in [p.get('arxiv_id') for p in cache['papers']]

    title = paper.get('title', '').lower()
    return any(title == p.get('title', '').lower() for p in cache['papers'])

def add_to_cache(paper, cache):
    """添加论文到缓存"""
    cache['papers'].append({
        'arxiv_id': paper.get('arxiv_id'),
        'title': paper.get('title'),
        'recommended_at': datetime.now().isoformat()
    })

    # 清理 30 天前的记录
    cutoff = datetime.now() - timedelta(days=30)
    cache['papers'] = [
        p for p in cache['papers']
        if datetime.fromisoformat(p['recommended_at']) > cutoff
    ]
