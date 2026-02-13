"""Video type detection based on content analysis"""

import re
from utils import log_info

# Type detection keywords
TYPE_KEYWORDS = {
    '教程类': [
        '第一步', '第二步', '第三步', '首先', '然后', '接下来', '最后',
        '参数', '设置', '配置', '操作', '安装', '下载', '打开',
        '步骤', '方法', '教程', '教学', '演示如何', '如何使用'
    ],
    '知识分享': [
        '观点', '认为', '我觉得', '个人', '经验', '建议', '总结',
        '理解', '看法', '分享', '心得', '体会', '感受', '思考',
        '应该', '可以', '重要的是', '关键在于'
    ],
    '产品演示': [
        '功能', '特点', '特性', '界面', '操作', '演示', '展示',
        '产品', '工具', '软件', '应用', '平台', '系统',
        '使用场景', '适合', '可以帮你', '解决'
    ]
}

def detect_video_type(text: str, threshold: float = 0.6) -> dict:
    """
    Detect video type based on content

    Args:
        text: Transcript text
        threshold: Confidence threshold

    Returns:
        dict with 'type', 'confidence', and 'keywords'
    """
    if not text:
        return {
            'type': '其他',
            'confidence': 0.0,
            'keywords': []
        }

    # Count keyword matches for each type
    type_scores = {}
    type_matched_keywords = {}

    for video_type, keywords in TYPE_KEYWORDS.items():
        matches = []
        for keyword in keywords:
            if keyword in text:
                matches.append(keyword)

        type_scores[video_type] = len(matches)
        type_matched_keywords[video_type] = matches

    # Find best match
    if not type_scores or max(type_scores.values()) == 0:
        return {
            'type': '其他',
            'confidence': 0.0,
            'keywords': []
        }

    best_type = max(type_scores, key=type_scores.get)
    best_score = type_scores[best_type]

    # Calculate confidence based on score and relative strength
    # Use a curve that gives higher confidence for multiple matches
    if best_score >= 8:
        confidence = 1.0
    elif best_score >= 5:
        confidence = 0.8
    elif best_score >= 3:
        confidence = 0.7
    else:
        confidence = min(best_score / 5.0, 0.6)

    # If score is too low, classify as "其他"
    if best_score < 3:  # At least 3 keyword matches
        return {
            'type': '其他',
            'confidence': confidence,
            'keywords': type_matched_keywords.get(best_type, [])
        }

    log_info(f"Detected type: {best_type} (confidence: {confidence:.2f})")
    log_info(f"Matched keywords: {', '.join(type_matched_keywords[best_type][:5])}")

    return {
        'type': best_type,
        'confidence': confidence,
        'keywords': type_matched_keywords[best_type]
    }
