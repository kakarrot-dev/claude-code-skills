import anthropic
import re
import time

def score_paper(paper, api_key, max_retries=3):
    """使用 Claude 评估论文相关性（0-40分）"""
    client = anthropic.Anthropic(api_key=api_key)

    prompt = f"""评估这篇论文的相关性（0-40分）：

标题：{paper['title']}
摘要：{paper.get('abstract', 'N/A')[:500]}

评分标准：
- 40分：核心技术直接相关
- 30分：相关领域重要进展
- 20分：边缘相关
- 10分：弱相关
- 0分：不相关

只返回数字分数。"""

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
                score = int(match.group())
                return min(max(score, 0), 40)

        except Exception as e:
            if attempt == max_retries - 1:
                return 0
            time.sleep(2)

    return 0
