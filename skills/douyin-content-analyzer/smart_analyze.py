#!/usr/bin/env python3
"""
抖音视频智能分析器（简化优化版 v3.0）

设计理念：
- 保证核心价值：高质量转录 + 完整保存
- 简化自动提取：避免低质量内容
- 优化用户体验：提供清晰框架，方便完善

新特性:
- ✅ 高质量转录 (Whisper medium 模型)
- ✅ 简繁自动转换
- ✅ 标点符号智能恢复
- ✅ Obsidian 优化格式
- ✅ 待完善框架（用户友好）
"""

import sys
import yaml
from pathlib import Path
from typing import Optional

# 导入各模块
import whisper
from topic_detector import TopicDetector
from text_processor import TextProcessor
from obsidian_generator import ObsidianKnowledgeGenerator
from index_updater import IndexUpdater


class SmartVideoAnalyzer:
    """智能视频分析器 v3.0（简化优化版）"""

    def __init__(self, config_path: str = "config.yaml"):
        """初始化分析器"""
        print("🚀 初始化智能视频分析器 v3.0...")

        # 加载配置
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = yaml.safe_load(f)

        # 初始化各模块
        self.topic_detector = TopicDetector(config_path)
        self.text_processor = TextProcessor()
        self.knowledge_generator = ObsidianKnowledgeGenerator(config_path)
        self.index_updater = IndexUpdater(config_path)

        # 加载 Whisper 模型
        model_name = self.config['whisper']['model']
        print(f"   📥 加载 Whisper 模型: {model_name}")
        self.model = whisper.load_model(model_name)

        # 临时目录
        self.temp_dir = Path(self.config['output']['local_temp_dir'])
        self.temp_dir.mkdir(exist_ok=True)

        print("   ✅ 初始化完成\n")

    def extract_audio(self, video_path: Path) -> Path:
        """提取音频"""
        import subprocess

        audio_path = self.temp_dir / f"{video_path.stem}.wav"

        cmd = [
            'ffmpeg', '-i', str(video_path),
            '-vn', '-acodec', 'pcm_s16le',
            '-ar', '16000', '-ac', '1',
            '-y', str(audio_path)
        ]

        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return audio_path

    def transcribe_audio(self, audio_path: Path) -> str:
        """转录音频（带进度显示）"""
        result = self.model.transcribe(
            str(audio_path),
            language=self.config['whisper']['language'],
            verbose=False
        )
        return result['text']

    def process_transcript(self, transcript: str) -> str:
        """处理转录文本（简繁转换 + 标点恢复）"""
        convert_simplified = self.config['text_processing']['convert_to_simplified']
        restore_punct = self.config['text_processing']['restore_punctuation']

        processed = self.text_processor.process(
            transcript,
            convert_simplified=convert_simplified,
            restore_punct=restore_punct
        )

        return processed

    def analyze_video(
        self,
        video_path: Path,
        author: str = "未知"
    ) -> Optional[Path]:
        """分析单个视频（完整流程）

        Args:
            video_path: 视频文件路径
            author: 作者名称

        Returns:
            生成的知识条目路径
        """
        print("=" * 60)
        print(f"🎬 处理视频: {video_path.name[:50]}")
        print("=" * 60)

        try:
            # 步骤1: 提取音频
            print(f"   🎙️  提取音频...")
            audio_path = self.extract_audio(video_path)

            # 步骤2: 转录音频
            model_name = self.config['whisper']['model']
            print(f"   🤖 转录音频（模型: {model_name}）...")
            raw_transcript = self.transcribe_audio(audio_path)
            print(f"   ✅ 转录完成，文本长度: {len(raw_transcript)} 字符")

            # 步骤3: 处理转录文本
            print(f"   🔄 处理文本（简繁转换 + 标点恢复）...")
            transcript = self.process_transcript(raw_transcript)

            # 保存处理后的转录
            if self.config['output']['keep_local_transcript']:
                transcript_file = self.temp_dir / f"{video_path.stem}-转录.txt"
                with open(transcript_file, 'w', encoding='utf-8') as f:
                    f.write(transcript)
                print(f"   💾 转录已保存: {transcript_file.name}")

            # 步骤4: 识别主题
            print(f"   🔍 识别视频主题...")
            topic, scores = self.topic_detector.detect_topic(transcript)
            self.topic_detector.print_detection_result(topic, scores)

            # 步骤5: 提取工具（基于关键词）
            tools = self.knowledge_generator.extract_tools(transcript)

            # 步骤6: 生成优化标题
            original_title = video_path.stem
            clean_title = self.knowledge_generator.sanitize_title(original_title)

            # 步骤7: 生成 Obsidian 格式知识条目
            print(f"   📝 生成 Obsidian 格式知识条目...")
            content = self.knowledge_generator.generate_knowledge_entry(
                title=clean_title,
                author=author,
                topic=topic,
                video_path=video_path,
                transcript=transcript,
                tools=tools if tools else None
            )

            # 步骤8: 保存到知识库
            video_id = self.knowledge_generator.generate_video_id(video_path)
            kb_path = self.knowledge_generator.save_to_knowledge_base(
                content, clean_title, topic, video_id
            )
            print(f"   ✅ 知识条目已保存: {kb_path.relative_to(kb_path.parent.parent)}")

            # 步骤9: 更新索引
            print(f"   📊 更新知识库索引...")
            self.index_updater.update_index()

            # 清理音频文件
            audio_path.unlink()

            print("\n" + "=" * 60)
            print("✅ 处理完成！")
            print("=" * 60)
            print(f"📄 知识条目: {kb_path}")
            print(f"🏷️  主题分类: {topic}")
            print(f"📊 质量评分: 高质量转录（待手动完善）")
            print("=" * 60)

            return kb_path

        except Exception as e:
            print(f"\n❌ 处理失败: {e}")
            import traceback
            traceback.print_exc()
            return None


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("=" * 60)
        print("🎬 抖音视频智能分析器 v3.0（简化优化版）")
        print("=" * 60)
        print("\n用法:")
        print("  python3 smart_analyze.py <视频路径> [作者名]")
        print("\n示例:")
        print("  python3 smart_analyze.py ./video.mp4 \"刺猬星球super-i\"")
        print("\n核心特性:")
        print("  ✅ Whisper medium 模型（高精度转录）")
        print("  ✅ 自动简繁转换")
        print("  ✅ 智能标点恢复")
        print("  ✅ Obsidian 优化格式")
        print("  ✅ 待完善框架（用户友好）")
        print("=" * 60)
        sys.exit(1)

    # 解析参数
    video_path = Path(sys.argv[1])
    author = sys.argv[2] if len(sys.argv) > 2 else "未知"

    # 检查文件
    if not video_path.exists():
        print(f"❌ 错误: 文件不存在 - {video_path}")
        sys.exit(1)

    # 创建分析器并处理
    analyzer = SmartVideoAnalyzer()
    result = analyzer.analyze_video(video_path, author)

    if result:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == '__main__':
    main()
