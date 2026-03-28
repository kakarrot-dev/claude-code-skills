import anthropic
import re
import time
from datetime import datetime

def score_paper(paper, api_key, project_context=None, github_repo=None, max_retries=3):
    """完整的 3 维度打分"""
    client = anthropic.Anthropic(api_key=api_key)

    # 1. 相关性（0-50分）- 带项目上下文
    abstract = paper.get('abstract', 'N/A')
    if abstract and isinstance(abstract, str):
        abstract = abstract[:800]
    else:
        abstract = 'N/A'

    if project_context:
        relevance_prompt = f"""评估论文与项目的相关性（0-50分）：

项目背景：
{project_context}

论文标题：{paper['title']}
论文摘要：{abstract}

评分标准：
- 40-50分：直接可应用，解决项目痛点
- 30-39分：相关技术方向，有参考价值
- 20-29分：间接相关，启发性
- 0-19分：无关或不适用

只返回数字。"""
    else:
        relevance_prompt = f"""评估论文相关性（0-50分）：

标题：{paper['title']}
摘要：{abstract}

只返回数字。"""

    relevance = _call_llm(client, relevance_prompt, max_retries)

    # 2. 学术质量（0-30分）
    citations = paper.get('citation_count', 0)
    if citations >= 100:
        quality_score = 30
    elif citations >= 50:
        quality_score = 22
    elif citations >= 10:
        quality_score = 15
    else:
        quality_score = 8

    # 3. 时效性（0-20分）
    pub_date = paper.get('published')
    if pub_date:
        try:
            from dateutil import parser as date_parser
            pub = date_parser.parse(pub_date)
            days_ago = (datetime.now(pub.tzinfo) - pub).days
            if days_ago <= 30:
                time_score = 20
            elif days_ago <= 90:
                time_score = 14
            elif days_ago <= 180:
                time_score = 10
            else:
                time_score = 5
        except:
            time_score = 10
    else:
        time_score = 10

    total = relevance + quality_score + time_score
    return {
        "total": total,
        "relevance": relevance,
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

def generate_recommendation_reason(paper, project_keywords, api_key, max_retries=3):
    """生成推荐理由（带重试）"""
    client = anthropic.Anthropic(api_key=api_key)

    abstract = paper.get('abstract', '')
    if abstract and isinstance(abstract, str):
        abstract = abstract[:300]
    else:
        abstract = ''

    prompt = f"""为什么推荐这篇论文给项目（关键词：{', '.join(project_keywords)}）？

论文标题：{paper['title']}
摘要：{abstract}

用 1-2 句话说明推荐理由。"""

    for attempt in range(max_retries):
        try:
            response = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=150,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text.strip()
        except Exception:
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                return "相关技术论文"

    return "相关技术论文"
