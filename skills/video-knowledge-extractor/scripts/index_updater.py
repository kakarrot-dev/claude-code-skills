"""
Index updater for OneDrive knowledge base

Maintains index.md with categorized document links
"""

import os
import re
from datetime import datetime
from utils import log_info, log_error, log_warning, get_date


def read_index(index_path: str) -> str:
    """
    Read existing index.md content

    Args:
        index_path: Path to index.md

    Returns:
        Index content as string, or empty string if file doesn't exist
    """
    if not os.path.exists(index_path):
        log_warning(f"Index file not found, will create new: {index_path}")
        return ""

    try:
        with open(index_path, 'r', encoding='utf-8') as f:
            return f.read()
    except (OSError, IOError) as e:
        log_error(f"Failed to read index: {e}")
        raise


def create_index_template(categories: list) -> str:
    """
    Create new index.md template

    Args:
        categories: List of category names

    Returns:
        Index template string
    """
    lines = [
        "# 视频知识库索引\n",
        f"> 最后更新：{get_date()}\n",
        "> 自动生成 by video-knowledge-extractor\n",
        "\n---\n\n"
    ]

    for category in categories:
        lines.append(f"## {category}\n\n")

    lines.append("\n---\n\n*本索引由 video-knowledge-extractor 自动维护*\n")

    return "\n".join(lines)


def add_document_to_index(
    index_content: str,
    topic: str,
    document_title: str,
    document_filename: str,
    video_duration: str,
    categories: list
) -> str:
    """
    Add new document entry to index under correct category

    Args:
        index_content: Current index content
        topic: Document topic/category
        document_title: Document title
        document_filename: Relative filename in knowledge base
        video_duration: Video duration string
        categories: List of all available categories

    Returns:
        Updated index content
    """
    # If index is empty, create template
    if not index_content or index_content.strip() == "":
        index_content = create_index_template(categories)

    # Find or create category section
    category_pattern = f"## {topic}"

    # Check if category section exists
    if category_pattern in index_content:
        # Find the category section
        category_start = index_content.find(category_pattern)

        # Find the next category section or end of file
        next_category_match = re.search(
            r'\n## ',
            index_content[category_start + len(category_pattern):]
        )

        if next_category_match:
            category_end = category_start + len(category_pattern) + next_category_match.start()
        else:
            # This is the last category, find the footer
            footer_match = re.search(r'\n---\n', index_content[category_start:])
            if footer_match:
                category_end = category_start + footer_match.start()
            else:
                category_end = len(index_content)

        # Extract category section
        category_section = index_content[category_start:category_end]

        # Add new entry
        today = get_date()
        new_entry = f"- [{document_title}]({document_filename}) - {video_duration} - {today}\n"

        # Check if entry already exists (avoid duplicates)
        if document_filename in category_section:
            log_warning(f"Document already in index: {document_filename}")
            return index_content

        # Insert new entry after category header
        # Find first line after ## Category
        header_end = category_section.find('\n') + 1
        updated_section = (
            category_section[:header_end] +
            new_entry +
            category_section[header_end:]
        )

        # Replace old section with updated section
        updated_index = (
            index_content[:category_start] +
            updated_section +
            index_content[category_end:]
        )

    else:
        # Category doesn't exist, add it before footer
        footer_match = re.search(r'\n---\n\n\*本索引', index_content)
        if footer_match:
            insert_pos = footer_match.start()
        else:
            # No footer found, append at end
            insert_pos = len(index_content)

        today = get_date()
        new_category_section = (
            f"\n## {topic}\n\n" +
            f"- [{document_title}]({document_filename}) - {video_duration} - {today}\n"
        )

        updated_index = (
            index_content[:insert_pos] +
            new_category_section +
            index_content[insert_pos:]
        )

    # Update timestamp in header
    updated_index = re.sub(
        r'> 最后更新：\d{4}-\d{2}-\d{2}',
        f'> 最后更新：{get_date()}',
        updated_index
    )

    return updated_index


def save_index(index_content: str, index_path: str) -> None:
    """
    Save updated index to file

    Args:
        index_content: Updated index content
        index_path: Path to index.md

    Raises:
        OSError: If file cannot be written
    """
    if not index_path:
        raise ValueError("index_path cannot be empty")

    # Ensure directory exists
    index_dir = os.path.dirname(index_path)
    if index_dir and not os.path.exists(index_dir):
        os.makedirs(index_dir, exist_ok=True)

    try:
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(index_content)
        log_info(f"Index updated: {index_path}")
    except (OSError, IOError) as e:
        log_error(f"Failed to save index: {e}")
        raise


def update_knowledge_base_index(
    knowledge_base_root: str,
    topic: str,
    document_title: str,
    document_filename: str,
    video_duration: str,
    categories: list
) -> None:
    """
    Update knowledge base index with new document

    Args:
        knowledge_base_root: Root path of knowledge base
        topic: Document topic/category
        document_title: Document title
        document_filename: Document filename (basename)
        video_duration: Video duration string
        categories: List of all available categories

    Raises:
        ValueError: If parameters are invalid
        OSError: If index cannot be updated
    """
    if not knowledge_base_root:
        raise ValueError("knowledge_base_root cannot be empty")
    if not topic:
        raise ValueError("topic cannot be empty")
    if not document_title:
        raise ValueError("document_title cannot be empty")
    if not document_filename:
        raise ValueError("document_filename cannot be empty")

    # Construct index path
    index_path = os.path.join(knowledge_base_root, 'index.md')

    # Read current index
    index_content = read_index(index_path)

    # Add document to index
    updated_index = add_document_to_index(
        index_content,
        topic,
        document_title,
        document_filename,
        video_duration,
        categories
    )

    # Save updated index
    save_index(updated_index, index_path)

    log_info(f"Added '{document_title}' to index under category '{topic}'")
