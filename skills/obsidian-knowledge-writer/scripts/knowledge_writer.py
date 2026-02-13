"""
Obsidian Knowledge Writer - 通用知识库写入工具

提供标准化接口，让任何 skill 都能将内容写入 Obsidian 知识库
"""

import os
import sys
import json
from datetime import datetime

# Add scripts directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils import log_info, log_error, load_config, get_date
from document_generator import generate_document, save_document
from index_updater import update_knowledge_base_index
from classifier import classify_topic


class KnowledgeWriter:
    """通用知识库写入器"""

    def __init__(self, config_path: str = None):
        """
        初始化知识库写入器

        Args:
            config_path: 配置文件路径（可选）
        """
        self.config = load_config(config_path)
        self.knowledge_base_root = os.path.expanduser(
            self.config['knowledge_base']['root_path']
        )

    def write_knowledge(
        self,
        content: dict,
        source_type: str = "article",
        source_file: str = None,
        auto_classify: bool = True
    ) -> dict:
        """
        写入知识到 Obsidian 知识库

        Args:
            content: 内容字典，包含：
                {
                    "title": "文章标题",
                    "summary": "内容摘要",
                    "key_points": ["要点1", "要点2"],
                    "detailed_notes": "详细笔记",
                    "steps": [],  # 可选，教程步骤
                    "concepts": [],  # 可选，关键概念
                    "suggestions": [],  # 可选，建议
                    "metadata": {
                        "difficulty": "入门/进阶/高级",
                        "keywords": ["关键词1", "关键词2"],
                        "scenarios": "适用场景"
                    }
                }
            source_type: 来源类型（article/video/conversation/web/...）
            source_file: 源文件名（可选）
            auto_classify: 是否自动分类（默认 True）

        Returns:
            结果字典：
            {
                "success": True/False,
                "document_path": "文档路径",
                "title": "最终标题",
                "topic": "分类",
                "error": "错误信息"（如果失败）
            }
        """
        try:
            # 验证必需字段
            required_fields = ['title', 'summary', 'key_points', 'detailed_notes']
            for field in required_fields:
                if field not in content:
                    raise ValueError(f"Missing required field: {field}")

            # 自动分类
            if auto_classify:
                # 使用详细笔记进行分类
                classification_text = content['detailed_notes']
                topic = classify_topic(classification_text, self.config)
                log_info(f"Auto-classified as: {topic}")
            else:
                topic = content.get('metadata', {}).get('topic', '其他')

            # 构造视频类型信息（为了兼容现有模板）
            video_type = {'type': source_type}

            # 构造转录信息（为了兼容现有模板）
            transcript = {
                'text': content.get('original_content', content['detailed_notes']),
                'language': content.get('language', 'zh'),
                'duration': content.get('duration', 0)
            }

            # 生成文档
            document = generate_document(
                content,
                transcript,
                video_type,
                topic,
                source_file or content['title'],
                self.knowledge_base_root
            )

            # 生成文件名
            from classifier import generate_filename
            document_filename = generate_filename(
                source_file or content['title'],
                topic,
                content['detailed_notes']
            )

            # 保存文档
            output_path = os.path.join(self.knowledge_base_root, document_filename)
            save_document(document, output_path)

            # 更新索引
            duration_str = self._format_duration(transcript.get('duration', 0))
            categories = list(self.config['knowledge_base']['categories'].keys())

            update_knowledge_base_index(
                self.knowledge_base_root,
                topic,
                content['title'],
                document_filename,
                duration_str,
                categories
            )

            log_info(f"Knowledge written successfully: {output_path}")

            return {
                "success": True,
                "document_path": output_path,
                "title": content['title'],
                "topic": topic
            }

        except Exception as e:
            log_error(f"Failed to write knowledge: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _format_duration(self, duration_sec: float) -> str:
        """格式化时长"""
        if duration_sec == 0:
            return "N/A"

        if duration_sec >= 60:
            minutes = int(duration_sec // 60)
            seconds = int(duration_sec % 60)
            return f"{minutes}分{seconds}秒"
        else:
            return f"{duration_sec:.0f}秒"


def main():
    """命令行接口示例"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Write knowledge to Obsidian knowledge base'
    )
    parser.add_argument(
        'content_file',
        help='Path to content JSON file'
    )
    parser.add_argument(
        '--source-type',
        default='article',
        help='Source type (article/video/conversation/...)'
    )
    parser.add_argument(
        '--no-auto-classify',
        action='store_true',
        help='Disable automatic classification'
    )

    args = parser.parse_args()

    # 加载内容
    with open(args.content_file, 'r', encoding='utf-8') as f:
        content = json.load(f)

    # 写入知识库
    writer = KnowledgeWriter()
    result = writer.write_knowledge(
        content,
        source_type=args.source_type,
        source_file=args.content_file,
        auto_classify=not args.no_auto_classify
    )

    # 输出结果
    if result['success']:
        print(f"✓ Knowledge written: {result['document_path']}")
        print(f"  Title: {result['title']}")
        print(f"  Topic: {result['topic']}")
    else:
        print(f"✗ Failed: {result['error']}")
        sys.exit(1)


if __name__ == '__main__':
    main()
