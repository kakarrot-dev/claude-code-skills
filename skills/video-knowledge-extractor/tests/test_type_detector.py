import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from type_detector import detect_video_type

def test_detect_tutorial_type():
    """Test tutorial type detection"""
    text = "今天教大家如何使用 Flux 模型。第一步，打开软件。第二步，设置参数为 steps=25。"
    result = detect_video_type(text)
    assert result['type'] == '教程类'
    assert result['confidence'] > 0.7

def test_detect_knowledge_type():
    """Test knowledge sharing type detection"""
    text = "我个人认为，AI 绘画的未来在于。根据我的经验，建议大家这样做。"
    result = detect_video_type(text)
    assert result['type'] == '知识分享'

def test_detect_product_type():
    """Test product demo type detection"""
    text = "这个功能可以帮你。界面操作非常简单。演示一下这个特点。"
    result = detect_video_type(text)
    assert result['type'] == '产品演示'
