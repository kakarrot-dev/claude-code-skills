"""
Document generator for video knowledge extractor

Converts analysis JSON to formatted Markdown using template
"""

import os
import json
from datetime import datetime
from utils import log_info, log_error, get_timestamp, get_date


def load_template(template_path: str = None) -> str:
    """
    Load document template

    Args:
        template_path: Path to template file

    Returns:
        Template content as string

    Raises:
        FileNotFoundError: If template file not found
    """
    if template_path is None:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        template_path = os.path.join(
            os.path.dirname(current_dir),
            'templates',
            'document_template.md'
        )

    if not os.path.exists(template_path):
        raise FileNotFoundError(f"Template not found: {template_path}")

    with open(template_path, 'r', encoding='utf-8') as f:
        return f.read()


def format_key_points(key_points: list) -> str:
    """Format key points as numbered list"""
    if not key_points:
        return "（无核心知识点）"

    lines = []
    for i, point in enumerate(key_points, 1):
        lines.append(f"{i}. {point}")

    return "\n".join(lines)


def format_steps(steps: list) -> str:
    """
    Format operation steps section

    Args:
        steps: List of step dicts with number, title, operation, parameters, notes

    Returns:
        Formatted steps section or empty string if no steps
    """
    if not steps or len(steps) == 0:
        return ""  # No steps section for non-tutorial videos

    lines = ["## 操作步骤\n"]

    for step in steps:
        step_num = step.get('number', 1)
        title = step.get('title', '')
        operation = step.get('operation', '')
        parameters = step.get('parameters', '')
        notes = step.get('notes', '')

        lines.append(f"### 步骤 {step_num}: {title}\n")

        if operation:
            lines.append(f"**操作：** {operation}\n")

        if parameters:
            lines.append(f"**参数：** {parameters}\n")

        if notes:
            lines.append(f"**注意：** {notes}\n")

    return "\n".join(lines)


def format_concepts(concepts: list) -> str:
    """
    Format key concepts with definitions

    Args:
        concepts: List of concept dicts with name and definition

    Returns:
        Formatted concepts section
    """
    if not concepts:
        return "（无关键概念）"

    lines = []
    for concept in concepts:
        name = concept.get('name', '')
        definition = concept.get('definition', '')
        lines.append(f"### {name}\n")
        lines.append(f"{definition}\n")

    return "\n".join(lines)


def format_suggestions(suggestions: list) -> str:
    """Format actionable suggestions as bullet list"""
    if not suggestions:
        return "（无建议）"

    lines = []
    for suggestion in suggestions:
        lines.append(f"- {suggestion}")

    return "\n".join(lines)


def format_suggestions_layered(suggestions: dict) -> dict:
    """
    Format layered suggestions into separate sections

    Args:
        suggestions: Dict with keys: immediate, advanced, pitfalls, best_practices

    Returns:
        Dict with formatted strings for each layer
    """
    result = {
        'immediate': '（无）',
        'advanced': '（无）',
        'pitfalls': '（无）',
        'best_practices': '（无）'
    }

    if not suggestions:
        return result

    # Format immediate suggestions
    if 'immediate' in suggestions and suggestions['immediate']:
        lines = []
        for i, item in enumerate(suggestions['immediate'], 1):
            lines.append(f"{i}. {item}")
        result['immediate'] = "\n".join(lines)

    # Format advanced suggestions
    if 'advanced' in suggestions and suggestions['advanced']:
        lines = []
        for i, item in enumerate(suggestions['advanced'], 1):
            lines.append(f"{i}. {item}")
        result['advanced'] = "\n".join(lines)

    # Format pitfalls
    if 'pitfalls' in suggestions and suggestions['pitfalls']:
        lines = []
        for item in suggestions['pitfalls']:
            lines.append(f"- {item}")
        result['pitfalls'] = "\n".join(lines)

    # Format best practices
    if 'best_practices' in suggestions and suggestions['best_practices']:
        lines = []
        for item in suggestions['best_practices']:
            lines.append(f"- {item}")
        result['best_practices'] = "\n".join(lines)

    return result


def format_timeline(timeline: list) -> str:
    """
    Format timeline section

    Args:
        timeline: List of timeline entries with time and content

    Returns:
        Formatted timeline section or empty string if no timeline
    """
    if not timeline or len(timeline) == 0:
        return ""

    lines = ["\n**时间轴标注**：\n"]

    for entry in timeline:
        time = entry.get('time', '')
        content = entry.get('content', '')
        lines.append(f"- {time} {content}")

    return "\n".join(lines)


def format_analyst_notes(analyst_notes: dict) -> dict:
    """
    Format analyst notes into separate sections

    Args:
        analyst_notes: Dict with video_characteristics, use_cases, further_learning

    Returns:
        Dict with formatted strings for each section
    """
    result = {
        'characteristics': '（无）',
        'use_cases': '（无）',
        'further_learning': '（无）'
    }

    if not analyst_notes:
        return result

    # Format video characteristics
    if 'video_characteristics' in analyst_notes and analyst_notes['video_characteristics']:
        lines = []
        for item in analyst_notes['video_characteristics']:
            lines.append(f"- {item}")
        result['characteristics'] = "\n".join(lines)

    # Format use cases
    if 'use_cases' in analyst_notes and analyst_notes['use_cases']:
        lines = []
        for item in analyst_notes['use_cases']:
            lines.append(f"- {item}")
        result['use_cases'] = "\n".join(lines)

    # Format further learning
    if 'further_learning' in analyst_notes and analyst_notes['further_learning']:
        lines = []
        for item in analyst_notes['further_learning']:
            lines.append(f"- {item}")
        result['further_learning'] = "\n".join(lines)

    return result


def format_list_items(items: list, prefix: str = "-") -> str:
    """
    Format a list of items with prefix

    Args:
        items: List of strings
        prefix: Prefix character (default: -)

    Returns:
        Formatted string
    """
    if not items:
        return "（无）"

    lines = []
    for item in items:
        lines.append(f"{prefix} {item}")

    return "\n".join(lines)


def format_keywords(keywords: list) -> str:
    """Format keywords as YAML list for Obsidian tags"""
    if not keywords:
        return "[]"

    # Return as YAML list format
    formatted = []
    for kw in keywords:
        formatted.append(f"  - {kw}")

    return "\n" + "\n".join(formatted)


def check_title_exists(title: str, knowledge_base_root: str) -> bool:
    """
    Check if a document with the same title already exists

    Args:
        title: Document title to check
        knowledge_base_root: Root path of knowledge base

    Returns:
        True if title exists, False otherwise
    """
    import glob

    if not os.path.exists(knowledge_base_root):
        return False

    # Search for markdown files with this title in frontmatter
    pattern = os.path.join(knowledge_base_root, "*.md")
    for filepath in glob.glob(pattern):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                # Check if title exists in YAML frontmatter
                if f"title: {title}" in content:
                    return True
        except (OSError, IOError):
            continue

    return False


def make_title_unique(title: str, knowledge_base_root: str, created_date: str) -> str:
    """
    Make title unique by adding date suffix if duplicate exists

    Args:
        title: Original title
        knowledge_base_root: Root path of knowledge base
        created_date: Document creation date (YYYY-MM-DD)

    Returns:
        Unique title
    """
    if not check_title_exists(title, knowledge_base_root):
        return title

    # Add date suffix to make it unique
    unique_title = f"{title} ({created_date})"

    # If still exists (unlikely), add counter
    counter = 2
    while check_title_exists(unique_title, knowledge_base_root):
        unique_title = f"{title} ({created_date}-{counter})"
        counter += 1

    log_info(f"Title conflict detected, using: {unique_title}")
    return unique_title


def optimize_title(original_title: str, topic: str) -> str:
    """
    Optimize title to format: [分类] 核心主题

    Args:
        original_title: Original title from analysis
        topic: Topic category

    Returns:
        Optimized title in format: topic · core_subject
    """
    # Check if title already has the topic prefix (from Claude analysis)
    if original_title.startswith(f"{topic} · "):
        # Title already formatted correctly, return as-is
        return original_title

    # Simplify title by removing redundant words
    simplified = original_title

    # Remove topic keywords from title to avoid redundancy
    # For example: "AI绘画" topic + "AI提示词..." title -> remove "AI" prefix
    if topic.startswith('AI') and simplified.startswith('AI'):
        # Remove "AI" from the beginning of title to avoid redundancy
        simplified = simplified[2:].strip()

    # Also check for common redundant patterns
    redundant_patterns = [
        ('能力提升', ''),  # "能力提升" is implied
        ('方法', '法'),     # "方法" -> "法"
    ]

    for pattern, replacement in redundant_patterns:
        if pattern in simplified:
            simplified = simplified.replace(pattern, replacement)

    # Clean up extra spaces
    simplified = ' '.join(simplified.split())

    # Combine with topic
    optimized = f"{topic} · {simplified}"

    return optimized


def generate_document(
    analysis: dict,
    transcript: dict,
    video_type: dict,
    topic: str,
    video_path: str,
    knowledge_base_root: str = None,
    template_path: str = None,
    author: str = "未知"
) -> str:
    """
    Generate formatted Markdown document from analysis

    Args:
        analysis: Analysis result dict from Claude
        transcript: Original transcript dict
        video_type: Video type detection result
        topic: Classified topic category
        video_path: Original video file path
        knowledge_base_root: Root path of knowledge base (for duplicate check)
        template_path: Optional custom template path
        author: Video author name

    Returns:
        Formatted Markdown document string

    Raises:
        ValueError: If required fields missing from analysis
        FileNotFoundError: If template not found
    """
    # Validate analysis has required fields
    required_fields = ['title', 'summary', 'key_points']
    for field in required_fields:
        if field not in analysis:
            raise ValueError(f"Missing required field in analysis: {field}")

    # Load template
    template = load_template(template_path)

    # Extract video filename
    video_filename = os.path.basename(video_path)

    # Get current timestamp
    timestamp = get_timestamp()

    # Format duration
    duration_sec = transcript.get('duration', 0)
    duration_str = f"{duration_sec:.0f}秒"
    if duration_sec >= 60:
        minutes = int(duration_sec // 60)
        seconds = int(duration_sec % 60)
        duration_str = f"{minutes}分{seconds}秒"

    # Format each section
    key_points_formatted = format_key_points(analysis.get('key_points', []))

    # Handle detailed_notes - now it can be a dict with structure and content
    detailed_notes = analysis.get('detailed_notes', '')
    if isinstance(detailed_notes, dict):
        detailed_notes = detailed_notes.get('content', '')

    steps_section = format_steps(analysis.get('steps', []))
    concepts_formatted = format_concepts(analysis.get('concepts', []))

    # Handle layered suggestions (new format)
    suggestions_dict = analysis.get('suggestions', {})
    if isinstance(suggestions_dict, dict):
        suggestions_formatted = format_suggestions_layered(suggestions_dict)
    else:
        # Fallback to old format (list)
        suggestions_formatted = {
            'immediate': format_suggestions(suggestions_dict),
            'advanced': '（无）',
            'pitfalls': '（无）',
            'best_practices': '（无）'
        }

    # Format timeline
    timeline_formatted = format_timeline(analysis.get('timeline', []))

    # Format analyst notes
    analyst_notes = analysis.get('analyst_notes', {})
    analyst_formatted = format_analyst_notes(analyst_notes)

    # Get metadata
    metadata = analysis.get('metadata', {})
    difficulty = metadata.get('difficulty', '未分类')
    keywords = metadata.get('keywords', [])
    tags_formatted = format_keywords(keywords)
    scenarios = metadata.get('scenarios', '通用')

    # New metadata fields
    category = metadata.get('category', topic)
    applicable_tools = metadata.get('applicable_tools', '通用')
    core_topics = metadata.get('core_topics', '')
    related_skills = format_list_items(metadata.get('related_skills', []))
    learning_outcomes = format_list_items(metadata.get('learning_outcomes', []))

    # Format keywords as backtick string
    keywords_formatted = ' '.join([f'`{kw}`' for kw in keywords]) if keywords else '（无）'

    # Get current date
    current_date = get_date()

    # Optimize title for Obsidian
    optimized_title = optimize_title(analysis['title'], topic)

    # Make title unique if duplicate exists
    if knowledge_base_root:
        optimized_title = make_title_unique(optimized_title, knowledge_base_root, current_date)

    # Build category display (may include multiple categories)
    category_display = category
    if category != topic:
        category_display = f"{topic} / {category}"

    # Language full name
    language = transcript.get('language', 'zh')
    language_full = '简体中文' if language == 'zh' else 'English'

    # Traditional/Simplified conversion indicator
    traditional_simplified = '✅ 已启用' if language == 'zh' else 'N/A'

    # Fill template
    document = template.format(
        title=optimized_title,
        date=current_date,
        video_type=video_type.get('type', '其他'),
        duration=duration_str,
        language=language,
        topic=topic,
        difficulty=difficulty,
        tags_list=tags_formatted,
        video_filename=video_filename,
        author=author,
        summary=analysis['summary'],
        key_points=key_points_formatted,
        detailed_notes=detailed_notes,
        steps_section=steps_section,
        concepts=concepts_formatted,
        suggestions_immediate=suggestions_formatted['immediate'],
        suggestions_advanced=suggestions_formatted['advanced'],
        suggestions_pitfalls=suggestions_formatted['pitfalls'],
        suggestions_best_practices=suggestions_formatted['best_practices'],
        scenarios=scenarios,
        metadata_category=category,
        applicable_tools=applicable_tools,
        core_topics=core_topics,
        keywords_formatted=keywords_formatted,
        related_skills=related_skills,
        learning_outcomes=learning_outcomes,
        original_transcript=transcript.get('text', ''),
        timeline_section=timeline_formatted,
        video_characteristics=analyst_formatted['characteristics'],
        use_cases=analyst_formatted['use_cases'],
        further_learning=analyst_formatted['further_learning'],
        generation_timestamp=timestamp,
        language_full=language_full,
        traditional_simplified=traditional_simplified
    )

    return document


def save_document(document: str, output_path: str) -> None:
    """
    Save generated document to file

    Args:
        document: Formatted Markdown document
        output_path: Output file path

    Raises:
        OSError: If file cannot be written
    """
    if not output_path:
        raise ValueError("output_path cannot be empty")

    # Ensure output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(document)
        log_info(f"Document saved to: {output_path}")
    except (OSError, IOError) as e:
        log_error(f"Failed to save document: {e}")
        raise
