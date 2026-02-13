"""Utility functions for video knowledge extractor"""

import hashlib
import yaml
import os
import re
from datetime import datetime
from pathlib import Path

def generate_video_id(video_path: str) -> str:
    """Generate 6-character hash ID from video path"""
    return hashlib.md5(video_path.encode()).hexdigest()[:6]

def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing special characters"""
    # Remove extension
    name = os.path.splitext(filename)[0]
    # Replace spaces and slashes with hyphens
    name = re.sub(r'[\s/\\]', '-', name)
    # Remove other special characters except Chinese, English, numbers, hyphens
    name = re.sub(r'[^\w\u4e00-\u9fff-]', '', name)
    return name

def load_config(config_path: str = None) -> dict:
    """Load configuration from YAML file"""
    if config_path is None:
        # Default to config.yaml in parent directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(os.path.dirname(current_dir), 'config.yaml')

    with open(config_path, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def get_timestamp() -> str:
    """Get current timestamp in YYYY-MM-DD HH:MM format"""
    return datetime.now().strftime("%Y-%m-%d %H:%M")

def get_date() -> str:
    """Get current date in YYYY-MM-DD format"""
    return datetime.now().strftime("%Y-%m-%d")

def ensure_dir(path: str) -> None:
    """Ensure directory exists, create if not"""
    Path(path).mkdir(parents=True, exist_ok=True)

def log_info(message: str) -> None:
    """Log info message"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] INFO - {message}")

def log_error(message: str) -> None:
    """Log error message"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] ERROR - {message}")

def log_warning(message: str) -> None:
    """Log warning message"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] WARN - {message}")
