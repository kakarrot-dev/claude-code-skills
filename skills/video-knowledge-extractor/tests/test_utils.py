import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

import hashlib
from utils import generate_video_id, sanitize_filename, load_config

def test_generate_video_id():
    """Test video ID generation from path"""
    video_id = generate_video_id("/path/to/video.mp4")
    assert len(video_id) == 6
    assert video_id.isalnum()

def test_sanitize_filename():
    """Test filename sanitization"""
    result = sanitize_filename("测试 视频/标题.mp4")
    assert "/" not in result
    assert result == "测试-视频-标题"

def test_load_config():
    """Test config loading"""
    config = load_config()
    assert "knowledge_base" in config
    assert "whisper" in config
