import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from classifier import classify_topic, generate_filename

def test_classify_ai_art():
    """Test AI art classification"""
    content = "使用 Stable Diffusion 和 Flux 模型生成图片，LoRA 模型很重要"
    result = classify_topic(content)
    assert result == "AI绘画"

def test_classify_programming():
    """Test programming classification"""
    content = "使用 Python 和 JavaScript 开发 API 接口"
    result = classify_topic(content)
    assert result == "编程开发"

def test_generate_filename():
    """Test filename generation"""
    filename = generate_filename("/path/video.mp4", "AI绘画", "Flux 提示词技巧分享")
    assert filename.startswith("video-")
    assert "flux" in filename.lower() or "提示词" in filename
    assert filename.endswith(".md")
