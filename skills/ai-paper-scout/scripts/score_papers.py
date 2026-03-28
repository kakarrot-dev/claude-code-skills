import anthropic
import re
import time
from datetime import datetime

def score_paper(paper, api_key, github_repo=None, max_retries=3):
    """完整的 4 维度打分"""
    client = anthropic.Anthropic(api_key=api_key)

    # 1. 相关性（0-40分）
    relevance_prompt = f"""评估论文相关性（0-40分）：

标题：{paper['title']}
摘要：{paper.get('abstract', 'N/A')[:500]}

只返回数字。"""

    relevance = _call_llm(client, relevance_prompt, max_retries)

    # 2. 代码实现（0-30分）
    if github_repo:
        code_score = 30
    else:
        code_score = 0

    # 3. 学术质量（0-20分）
    citations = paper.get('citation_count', 0)
    if citations >= 100:
        quality_score = 20
    elif citations >= 50:
        quality_score = 15
    elif citations >= 10:
        quality_score = 10
    else:
        quality_score = 5

    # 4. 时效性（0-10分）
    pub_date = paper.get('published')
    if pub_date:
        try:
            from dateutil import parser as date_parser
            pub = date_parser.parse(pub_date)
            days_ago = (datetime.now(pub.tzinfo) - pub).days
            if days_ago <= 30:
                time_score = 10
            elif days_ago <= 90:
                time_score = 7
            elif days_ago <= 180:
                time_score = 5
            else:
                time_score = 2
        except:
            time_score = 5
    else:
        time_score = 5

    total = relevance + code_score + quality_score + time_score
    return {
        "total": total,
        "relevance": relevance,
        "code": code_score,
        "quality": quality_score,
        "time": time_score
    }

def _call_llm(client, prompt, max_retries):
    """调用 LLM 并提取分数"""
    for attempt in range(max_retries):
        try:
            response = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=50,
                messages=[{"role": "user", "content": prompt}]
            )
            text = response.content[0].text.strip()
            match = re.search(r'\d+', text)
            if match:
                return int(match.group())
        except Exception:
            if attempt == max_retries - 1:
                return 0
            time.sleep(2)
    return 0

def generate_recommendation_reason(paper, project_keywords, api_key):
    """生成推荐理由"""
    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""为什么推荐这篇论文给项目（关键词：{', '.join(project_keywords)}）？

论文标题：{paper['title']}
摘要：{paper.get('abstract', '')[:300]}

用 1-2 句话说明推荐理由。"""

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=150,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text.strip()
    except:
        return "相关技术论文"
