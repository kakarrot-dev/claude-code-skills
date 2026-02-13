import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

import hashlib
import tempfile
import shutil
import pytest
from utils import (generate_video_id, sanitize_filename, load_config,
                   get_timestamp, get_date, ensure_dir, log_info, log_error, log_warning)

def test_generate_video_id():
    """Test video ID generation from path"""
    video_id = generate_video_id("/path/to/video.mp4")
    assert len(video_id) == 6
    assert video_id.isalnum()
    # Test deterministic behavior
    video_id2 = generate_video_id("/path/to/video.mp4")
    assert video_id == video_id2
    # Test empty input raises ValueError
    with pytest.raises(ValueError):
        generate_video_id("")

def test_sanitize_filename():
    """Test filename sanitization"""
    result = sanitize_filename("测试 视频/标题.mp4")
    assert "/" not in result
    assert result == "测试-视频-标题"
    # Test edge cases
    assert sanitize_filename("") == "untitled"
    assert sanitize_filename("   ") == "untitled"
    assert sanitize_filename("@#$%^&*") == "untitled"

def test_load_config():
    """Test config loading"""
    config = load_config()
    assert "knowledge_base" in config
    assert "whisper" in config

def test_get_timestamp():
    """Test timestamp generation"""
    timestamp = get_timestamp()
    assert len(timestamp) == 16  # YYYY-MM-DD HH:MM format
    assert timestamp[4] == '-'
    assert timestamp[7] == '-'
    assert timestamp[10] == ' '
    assert timestamp[13] == ':'

def test_get_date():
    """Test date generation"""
    date = get_date()
    assert len(date) == 10  # YYYY-MM-DD format
    assert date[4] == '-'
    assert date[7] == '-'

def test_ensure_dir():
    """Test directory creation"""
    temp_dir = tempfile.mkdtemp()
    try:
        test_path = os.path.join(temp_dir, "test", "nested", "dir")
        ensure_dir(test_path)
        assert os.path.exists(test_path)
        assert os.path.isdir(test_path)
    finally:
        shutil.rmtree(temp_dir)

def test_log_functions(capsys):
    """Test logging functions"""
    log_info("Test info message")
    captured = capsys.readouterr()
    assert "INFO - Test info message" in captured.out

    log_error("Test error message")
    captured = capsys.readouterr()
    assert "ERROR - Test error message" in captured.out

    log_warning("Test warning message")
    captured = capsys.readouterr()
    assert "WARN - Test warning message" in captured.out
