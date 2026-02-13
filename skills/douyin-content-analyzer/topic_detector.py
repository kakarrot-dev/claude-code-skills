#!/usr/bin/env python3
"""
主题识别模块
功能：
- 读取转录文本分析内容主题
- 基于关键词和语义理解识别所属类别
- 自动归类到 OneDrive 知识库对应主题目录
"""

import yaml
from pathlib import Path
from typing import Dict, List, Tuple


class TopicDetector:
    """主题识别器"""

    def __init__(self, config_path: str = "config.yaml"):
        """初始化主题识别器

        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        self.keywords_map = self.config['topic_detection']['keywords']
        self.default_topic = self.config['topic_detection']['default_topic']
        self.threshold = self.config['topic_detection'].get('threshold', 1)

    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")

        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def detect_topic(self, transcript_text: str) -> Tuple[str, Dict[str, int]]:
        """识别文本主题

        Args:
            transcript_text: 转录文本

        Returns:
            (主题名称, 各主题得分字典)
        """
        if not transcript_text:
            return self.default_topic, {}

        # 统计每个主题的关键词匹配次数
        topic_scores = {}

        for topic, keywords in self.keywords_map.items():
            score = sum(1 for kw in keywords if kw in transcript_text)
            topic_scores[topic] = score

        # 找到最高分
        max_score = max(topic_scores.values())

        if max_score >= self.threshold:
            # 返回得分最高的主题
            detected_topic = max(topic_scores, key=topic_scores.get)
            return detected_topic, topic_scores
        else:
            # 所有主题得分都低于阈值，使用默认主题
            return self.default_topic, topic_scores

    def get_all_topics(self) -> List[str]:
        """获取所有可用主题列表"""
        return self.config['knowledge_base']['topics']

    def print_detection_result(self, topic: str, scores: Dict[str, int]):
        """打印主题识别结果

        Args:
            topic: 识别出的主题
            scores: 各主题得分
        """
        print(f"\n   🏷️  主题识别结果: {topic}")
        print(f"   📊 各主题匹配度：")
        for t, score in sorted(scores.items(), key=lambda x: x[1], reverse=True):
            if score > 0:
                marker = "✓" if t == topic else " "
                print(f"      {marker} {t}: {score} 个关键词")


def main():
    """测试主题识别功能"""
    import sys

    if len(sys.argv) < 2:
        print("用法: python3 topic_detector.py <测试文本>")
        print("示例: python3 topic_detector.py '今天教大家使用 Flux 模型生成图片'")
        sys.exit(1)

    test_text = sys.argv[1]

    detector = TopicDetector()
    topic, scores = detector.detect_topic(test_text)

    print(f"\n测试文本: {test_text}")
    detector.print_detection_result(topic, scores)


if __name__ == '__main__':
    main()
