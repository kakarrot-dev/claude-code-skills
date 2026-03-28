"""Topic classification and filename generation"""

import re
from utils import load_config, generate_video_id, sanitize_filename, log_info

def classify_topic(content: str, config: dict = None) -> str:
    """
    Classify content into topic category

    Args:
        content: Full document content
        config: Configuration dict

    Returns:
        Topic category name
    """
    if config is None:
        config = load_config()

    categories = config['knowledge_base']['categories']
    threshold = config['knowledge_base'].get('classification_threshold', 2)

    # Count keyword matches for each category
    category_scores = {}

    for category, category_config in categories.items():
        keywords = category_config.get('keywords', [])
        if not keywords:  # "其他" category
            continue

        # Count matches
        matches = sum(1 for keyword in keywords if keyword in content)
        category_scores[category] = matches

    # Find best match
    if not category_scores or max(category_scores.values()) < threshold:
        log_info(f"Topic classified as: 其他 (no clear match)")
        return "其他"

    best_category = max(category_scores, key=category_scores.get)
    score = category_scores[best_category]

    log_info(f"Topic classified as: {best_category} ({score} keyword matches)")

    return best_category

def generate_filename(video_path: str, topic: str, content: str, title: str = None, max_keywords: int = 3) -> str:
    """
    Generate semantic filename for knowledge document

    Args:
        video_path: Path to original video
        topic: Classified topic
        content: Document content for keyword extraction
        title: Document title (if provided, use as filename)
        max_keywords: Maximum keywords to include in filename

    Returns:
        Filename in format: {title}.md or video-{id}-{keywords}.md
    """
    # If title is provided, use it directly
    if title:
        from utils import sanitize_filename
        filename = sanitize_filename(title) + '.md'
        return filename

    video_id = generate_video_id(video_path)

    # Extract title keywords from content
    # Look for title in markdown (first # heading)
    title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if title_match:
        title = title_match.group(1).strip()
    else:
        # Use first line
        title = content.split('\n')[0][:50]

    # Sanitize and limit length
    keywords = sanitize_filename(title)[:30]

    # Build filename
    filename = f"video-{video_id}-{keywords}.md"

    return filename
