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
    duration = transcript.get('duration', 0)

    prompt = f"""请对以下视频转录内容进行**深度分析**，生成**参考文档级别**的结构化知识文档。

## 视频信息
- 语言：{language}
- 类型：{detected_type}（置信度：{confidence:.2f}）
- 时长：{duration:.0f}秒

## 核心原则
**最重要：完整、准确、无误、不删减、不添油加醋**

严格基于转录内容进行分析，忠实于原视频。不要添加转录中没有的内容，也不要删减重要信息。

## 质量标准参考

请参考以下高质量知识文档的标准进行分析：

1. **内容摘要**：2-3句话深入概括，不仅说"是什么"，更要说"为什么"和"怎么做"
2. **核心知识点**：提炼关键要点，每个知识点用粗体标注核心术语
3. **详细笔记**：结构化展开，包含问题诊断、方法详解、原理说明等分段内容
4. **操作步骤**：详细的步骤说明，包含示例对比（❌ 错误示范 vs ✅ 正确示范）
5. **关键概念解释**：深度解释，包含定义、特点、类比、与其他概念的区别
6. **可操作建议**：分层提供（立即可行、进阶提升、常见陷阱）
7. **时间轴标注**：标注重要内容在视频中的时间点
8. **分析者注释**：总结视频特点、适用场景、延伸学习建议

## 输出格式

请按以下 JSON 格式返回分析结果：

```json
{{
  "title": "从内容中提取2-5个关键词组成简洁标题",

  "summary": "2-3句话深入概括主要内容。不仅说'是什么'，更要说'为什么'和'怎么做'。例如：'本视频揭示了XX的根本原因：YYYY。视频强调ZZZZ，并提供了N个关键方法...核心理念是...'",

  "key_points": [
    "**核心术语**：知识点描述（用粗体标注关键术语）",
    "**第二个术语**：描述...",
    "..."
  ],

  "detailed_notes": {{
    "structure": "markdown",
    "content": "### 问题诊断（如适用）\\n\\n**常见错误**：...\\n- 症状：...\\n- 根本原因：...\\n- 后果：...\\n\\n**核心认知**\\n- 要点1\\n- 要点2\\n\\n### 核心方法详解\\n\\n#### 方法一：XXX\\n\\n详细描述...\\n\\n**原理**：原理说明\\n\\n**效果**：\\n- 效果1\\n- 效果2\\n\\n**示例**：\\n❌ **错误示范**：...\\n✅ **正确示范**：...\\n\\n#### 方法二：XXX\\n\\n...\\n\\n（保持完整性，覆盖所有重要内容）\\n\\n**注意：使用 ### 作为大节标题（如：问题诊断、核心方法详解），#### 作为子节标题（如：方法一、方法二），粗体用于强调关键术语**"
  }},

  "steps": [
    {{
      "number": 1,
      "title": "步骤标题",
      "description": "详细的步骤说明",
      "examples": {{
        "wrong": "❌ **错误示范**：具体错误例子",
        "correct": "✅ **正确示范**：具体正确例子"
      }},
      "parameters": "参数设置（如有）",
      "notes": "注意事项（如有）"
    }}
  ],

  "concepts": [
    {{
      "name": "概念名称",
      "definition": "清晰的定义（必须来自视频）",
      "characteristics": "特点说明（如适用）",
      "analogy": "类比说明（帮助理解，如适用）",
      "distinction": "与其他概念的区别（如适用）"
    }}
  ],

  "suggestions": {{
    "immediate": [
      "立即可行的建议1",
      "立即可行的建议2"
    ],
    "advanced": [
      "进阶提升的建议1",
      "进阶提升的建议2"
    ],
    "pitfalls": [
      "❌ **避免**：常见陷阱1",
      "❌ **避免**：常见陷阱2"
    ],
    "best_practices": [
      "✅ **正确**：最佳实践1",
      "✅ **正确**：最佳实践2"
    ]
  }},

  "timeline": [
    {{
      "time": "0:00-0:04",
      "content": "内容描述"
    }},
    {{
      "time": "0:04-0:15",
      "content": "内容描述"
    }}
  ],

  "metadata": {{
    "difficulty": "入门/进阶/高级",
    "category": "类别（如：AI绘画、提示词工程等）",
    "keywords": ["关键词1", "关键词2", "..."],
    "applicable_tools": "适用工具（如：Midjourney, Stable Diffusion等）",
    "core_topics": "核心主题",
    "related_skills": ["相关技能1", "相关技能2"],
    "learning_outcomes": ["学习收益1", "学习收益2"],
    "scenarios": "适用场景描述"
  }},

  "analyst_notes": {{
    "video_characteristics": [
      "✅ 视频特点1（如：结构清晰、案例具体等）",
      "✅ 视频特点2"
    ],
    "use_cases": [
      "适用场景1",
      "适用场景2"
    ],
    "further_learning": [
      "延伸学习建议1",
      "延伸学习建议2"
    ]
  }}
}}
```

## 特殊说明

1. **详细笔记（detailed_notes）**：
   - 使用 Markdown 格式组织内容
   - 使用 ### 作为主要章节标题（如："### 问题诊断"、"### 核心方法详解"）
   - 使用 #### 作为子章节标题（如："#### 方法一：..."、"#### 方法二：..."）
   - 使用粗体 ** 强调关键术语和要点
   - 如果是问题解决类视频，包含"### 问题诊断"部分
   - 如果是方法讲解类视频，包含"### 核心方法详解"部分
   - 使用列表、粗体、示例等丰富格式
   - **重要**：不要使用一级标题 #，因为文件名已经是标题

2. **操作步骤（steps）**：
   - 如果是教程类视频，必须详细提取
   - 包含具体的示例对比（错误 vs 正确）
   - 如果不是教程类，可以为空数组 []

3. **关键概念（concepts）**：
   - 深度解释，不只是简单定义
   - 包含特点、类比、区别等帮助理解的内容

4. **可操作建议（suggestions）**：
   - 分为四个层次：immediate（立即可行）、advanced（进阶提升）、pitfalls（常见陷阱）、best_practices（最佳实践）
   - 每个层次提供具体、可执行的建议

5. **时间轴（timeline）**：
   - 标注视频中重要内容的时间点
   - 格式：MM:SS-MM:SS 或 M:SS-M:SS
   - 帮助用户快速定位关键内容

6. **分析者注释（analyst_notes）**：
   - 总结视频的特点和优势
   - 说明适用场景
   - 提供延伸学习建议

7. **语言处理**：
   - 如果转录是英文，请将所有提取的内容翻译为简体中文
   - 保持专业术语的准确性

8. **完整性要求**：
   - key_points、detailed_notes、concepts 必须完整，不能遗漏重要信息
   - 所有内容必须来自转录，不要补充视频外的知识

## 原始转录

```
{text}
```

请开始深度分析，直接输出 JSON 结果，不要有其他说明文字。"""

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
