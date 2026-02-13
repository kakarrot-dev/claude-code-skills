"""Utility functions for video knowledge extractor"""

import hashlib
import yaml
import os
import re
from datetime import datetime
from pathlib import Path

try:
    from opencc import OpenCC
    _opencc_available = True
    _converter = None
except ImportError:
    _opencc_available = False
    _converter = None

# Timestamp format constants
TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M"

def generate_video_id(video_path: str) -> str:
    """Generate 6-character hash ID from video path"""
    if not video_path:
        raise ValueError("video_path cannot be empty")
    return hashlib.sha256(video_path.encode()).hexdigest()[:6]

def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing special characters"""
    if not filename or not filename.strip():
        return "untitled"

    # Remove extension
    name = os.path.splitext(filename)[0]
    # Replace spaces and slashes with hyphens
    name = re.sub(r'[\s/\\]', '-', name)
    # Remove other special characters except Chinese, English, numbers, hyphens
    name = re.sub(r'[^\w\u4e00-\u9fff-]', '', name)

    # Handle edge case: if all characters were removed
    if not name or not name.strip():
        return "untitled"

    return name

def load_config(config_path: str = None) -> dict:
    """Load configuration from YAML file"""
    if config_path is None:
        # Default to config.yaml in parent directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(os.path.dirname(current_dir), 'config.yaml')

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        log_error(f"Configuration file not found: {config_path}")
        raise
    except yaml.YAMLError as e:
        log_error(f"Error parsing YAML configuration: {e}")
        raise

def get_timestamp() -> str:
    """Get current timestamp in YYYY-MM-DD HH:MM format"""
    return datetime.now().strftime(DATETIME_FORMAT)

def get_date() -> str:
    """Get current date in YYYY-MM-DD format"""
    return datetime.now().strftime(DATE_FORMAT)

def ensure_dir(path: str) -> None:
    """Ensure directory exists, create if not"""
    try:
        Path(path).mkdir(parents=True, exist_ok=True)
    except (OSError, PermissionError) as e:
        log_error(f"Failed to create directory {path}: {e}")
        raise

def log_info(message: str) -> None:
    """Log info message"""
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
    print(f"[{timestamp}] INFO - {message}")

def log_error(message: str) -> None:
    """Log error message"""
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
    print(f"[{timestamp}] ERROR - {message}")

def log_warning(message: str) -> None:
    """Log warning message"""
    timestamp = datetime.now().strftime(TIMESTAMP_FORMAT)
    print(f"[{timestamp}] WARN - {message}")

def traditional_to_simplified(text: str) -> str:
    """Convert traditional Chinese to simplified Chinese

    Args:
        text: Text containing traditional Chinese characters

    Returns:
        Text with traditional Chinese converted to simplified

    Raises:
        ImportError: If opencc library is not available
    """
    global _converter, _opencc_available

    # Handle None and empty strings
    if text is None or text == "":
        return text if text is not None else ""

    # Check if opencc is available
    if not _opencc_available:
        log_warning("opencc library not available, skipping traditional to simplified conversion")
        return text

    try:
        # Initialize converter lazily (only once)
        if _converter is None:
            _converter = OpenCC('t2s')  # Traditional to Simplified

        # Convert and return
        return _converter.convert(text)
    except Exception as e:
        log_warning(f"Failed to convert traditional to simplified: {e}")
        return text  # Return original text on error

