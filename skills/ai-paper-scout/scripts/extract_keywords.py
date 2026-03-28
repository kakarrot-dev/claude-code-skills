import anthropic
import json
from pathlib import Path
from datetime import datetime, timedelta

def extract_keywords(project_path, api_key):
    """从项目文档提取技术关键词"""
    cache_file = Path(__file__).parent.parent / "memory" / "keywords_cache.json"
    cache_file.parent.mkdir(exist_ok=True)

    # 检查缓存
    if cache_file.exists():
        cache = json.load(open(cache_file))
        if cache.get('project') == project_path:
            cached_time = datetime.fromisoformat(cache['timestamp'])
            if datetime.now() - cached_time < timedelta(days=7):
                return cache['keywords']

    # 读取项目文档
    docs = []
    for file in ['README.md', 'CLAUDE.md', 'package.json']:
        path = Path(project_path) / file
        if path.exists():
            docs.append(path.read_text()[:2000])

    if not docs:
        return []

    # LLM 提取关键词
    client = anthropic.Anthropic(api_key=api_key)
    prompt = f"""从以下项目文档提取 5-10 个技术关键词（英文）：

{' '.join(docs)[:3000]}

只返回逗号分隔的关键词列表。"""

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=100,
        messages=[{"role": "user", "content": prompt}]
    )

    keywords = response.content[0].text.strip().split(',')
    keywords = [k.strip() for k in keywords if k.strip()]

    # 保存缓存
    cache_file.write_text(json.dumps({
        'project': project_path,
        'keywords': keywords,
        'timestamp': datetime.now().isoformat()
    }))

    return keywords
