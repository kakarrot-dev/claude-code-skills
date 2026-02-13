"""
Content analysis using Claude Code

This module generates a structured prompt for Claude Code to analyze
the transcript and extract knowledge in the required 8-module format.
"""

import json
import re
from utils import log_info, log_warning, get_timestamp

def generate_analysis_prompt(transcript: dict, video_type: dict, video_path: str) -> str:
    """
    Generate prompt for Claude Code to analyze content

    Args:
        transcript: Transcript dict from transcriber
        video_type: Type detection result
        video_path: Original video path

    Returns:
        Formatted prompt string
    """
    language = transcript['language']
    text = transcript['text']
    detected_type = video_type['type']
    confidence = video_type['confidence']

    prompt = f"""请对以下视频转录内容进行深度分析，并生成结构化的知识文档。

## 视频信息
- 语言：{language}
- 类型：{detected_type}（置信度：{confidence:.2f}）
- 时长：{transcript.get('duration', 0):.0f}秒

## 核心原则
**最重要：完整、准确、无误、不删减、不添油加醋**

严格基于转录内容进行分析，忠实于原视频。不要添加转录中没有的内容，也不要删减重要信息。

## 分析要求

请按以下8个模块提取内容，以 JSON 格式返回：

```json
{{
  "title": "视频标题（从内容中提取2-5个关键词组成）",
  "summary": "2-3句话概括主要内容",
  "key_points": [
    "知识点1（来自转录）",
    "知识点2（来自转录）",
    "..."
  ],
  "detailed_notes": "完整的内容展开，按逻辑组织成段落。保持完整性，覆盖所有重要内容。",
  "steps": [
    {{
      "number": 1,
      "title": "步骤标题",
      "operation": "具体操作",
      "parameters": "参数设置（如有）",
      "notes": "注意事项（如有）"
    }}
  ],
  "concepts": [
    {{
      "name": "概念名称",
      "definition": "定义/解释（必须来自视频）"
    }}
  ],
  "suggestions": [
    "建议1（必须来自视频明确提到的）",
    "建议2"
  ],
  "metadata": {{
    "difficulty": "入门/进阶/高级",
    "keywords": ["关键词1", "关键词2", "..."],
    "scenarios": "适用场景描述"
  }}
}}
```

## 特殊说明

1. **如果是教程类视频**，请详细提取 steps（操作步骤）
2. **如果不是教程类**，steps 可以为空数组 []
3. **所有内容必须来自转录**，不要补充视频外的知识
4. **如果转录是英文**，请将所有提取的内容翻译为简体中文
5. **key_points 和 detailed_notes 必须完整**，不能遗漏重要信息

## 原始转录

```
{text}
```

请开始分析，直接输出 JSON 结果，不要有其他说明文字。"""

    return prompt

def parse_analysis_response(response: str) -> dict:
    """
    Parse Claude's analysis response

    Args:
        response: Raw response from Claude

    Returns:
        Parsed analysis dict

    Raises:
        ValueError: If response cannot be parsed as JSON
    """
    # Try to extract JSON from response
    # Claude might wrap it in markdown code blocks

    # Remove markdown code blocks if present
    json_match = re.search(r'```(?:json)?\s*(\{.*?\})\s*```', response, re.DOTALL)
    if json_match:
        json_str = json_match.group(1)
    else:
        # Assume the whole response is JSON
        json_str = response.strip()

    try:
        analysis = json.loads(json_str)
        return analysis
    except json.JSONDecodeError as e:
        log_warning(f"Failed to parse JSON: {e}")
        log_warning(f"Raw response: {response[:500]}...")
        raise ValueError("Failed to parse Claude's response as JSON")

def request_claude_analysis(prompt: str) -> str:
    """
    Request analysis from Claude Code

    This function is meant to be called interactively by Claude Code itself.
    When the script runs, it will output the prompt and wait for Claude
    to provide the analysis.

    Args:
        prompt: Analysis prompt

    Returns:
        Claude's response
    """
    print("\n" + "=" * 60)
    print("CLAUDE CODE ANALYSIS REQUIRED")
    print("=" * 60)
    print("\nPlease analyze the following content:\n")
    print(prompt)
    print("\n" + "=" * 60)
    print("Waiting for analysis...")
    print("=" * 60 + "\n")

    # In actual execution, Claude Code will read this prompt
    # and provide the analysis which will be captured
    # For now, this is a placeholder that will be integrated
    # with Claude Code's execution environment

    return ""  # Placeholder
