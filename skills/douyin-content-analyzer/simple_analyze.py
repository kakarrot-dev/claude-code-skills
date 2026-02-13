#!/usr/bin/env python3
"""
抖音视频分析脚本 - 集成版
功能：
1. 提取音频
2. Whisper 转录
3. 主题识别
4. 生成知识库条目
5. 更新索引
"""

import sys
from pathlib import Path
import subprocess
import yaml

# 导入自定义模块
from topic_detector import TopicDetector
from knowledge_generator import KnowledgeGenerator
from index_updater import IndexUpdater


class DouyinVideoAnalyzer:
    """抖音视频分析器"""

    def __init__(self, config_path: str = "config.yaml"):
        """初始化分析器

        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        self.output_dir = Path(self.config['output']['local_temp_dir'])
        self.output_dir.mkdir(exist_ok=True)

        # 初始化模块
        self.topic_detector = TopicDetector(config_path)
        self.knowledge_generator = KnowledgeGenerator(config_path)
        self.index_updater = IndexUpdater(config_path)

        # Whisper 配置
        self.whisper_model = self.config['whisper']['model']
        self.whisper_language = self.config['whisper']['language']

    def _load_config(self, config_path: str):
        """加载配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def extract_audio(self, video_path: Path) -> Path:
        """从视频中提取音频

        Args:
            video_path: 视频文件路径

        Returns:
            音频文件路径
        """
        audio_path = video_path.with_suffix('.mp3')
        temp_audio = self.output_dir / audio_path.name

        if temp_audio.exists():
            print(f"   ⏭️  音频已存在: {temp_audio.name}")
            return temp_audio

        print(f"   🎙️  提取音频: {video_path.name}")

        cmd = [
            'ffmpeg',
            '-i', str(video_path),
            '-vn',
            '-acodec', 'libmp3lame',
            '-q:a', '2',
            '-y',
            str(temp_audio)
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return temp_audio
        except subprocess.CalledProcessError as e:
            print(f"   ⚠️  音频提取失败: {e}")
            return None

    def transcribe(self, audio_path: Path) -> str:
        """使用 Whisper 转录音频

        Args:
            audio_path: 音频文件路径

        Returns:
            转录文本
        """
        print(f"   🤖 使用 Whisper 转录音频（模型: {self.whisper_model}）...")

        try:
            import whisper
            model = whisper.load_model(self.whisper_model)
            result = model.transcribe(
                str(audio_path),
                language=self.whisper_language
            )
            transcript = result['text']
            print(f"   ✅ 转录完成，文本长度: {len(transcript)} 字符")
            return transcript
        except ImportError:
            print("   ⚠️  需要安装 whisper: pip install openai-whisper")
            return None
        except Exception as e:
            print(f"   ⚠️  转录失败: {e}")
            return None

    def save_local_transcript(self, video_path: Path, transcript: str) -> Path:
        """保存本地转录文件（可选）

        Args:
            video_path: 视频文件路径
            transcript: 转录文本

        Returns:
            本地转录文件路径
        """
        if not self.config['output']['keep_local_transcript']:
            return None

        output_path = self.output_dir / f"{video_path.stem}-转录.txt"

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(transcript)

        print(f"   💾 本地转录已保存: {output_path}")
        return output_path

    def process_video(self, video_path: Path, author: str = "未知") -> Path:
        """处理单个视频

        Args:
            video_path: 视频文件路径
            author: 作者名称（可选）

        Returns:
            知识库条目文件路径
        """
        print(f"\n{'='*60}")
        print(f"🎬 处理视频: {video_path.name}")
        print(f"{'='*60}")

        # 步骤1: 提取音频
        audio_path = self.extract_audio(video_path)
        if not audio_path:
            return None

        # 步骤2: 转录音频
        transcript = self.transcribe(audio_path)
        if not transcript:
            return None

        # 步骤3: 保存本地转录（可选）
        self.save_local_transcript(video_path, transcript)

        # 步骤4: 识别主题
        print(f"\n   🔍 识别视频主题...")
        topic, scores = self.topic_detector.detect_topic(transcript)
        self.topic_detector.print_detection_result(topic, scores)

        # 步骤5: 生成知识库条目
        print(f"\n   📝 生成知识库条目...")
        kb_path = self.knowledge_generator.create_knowledge_entry(
            video_path,
            transcript,
            topic,
            author
        )
        print(f"   ✅ 知识条目已保存: {kb_path}")

        # 步骤6: 更新索引
        print(f"\n   📊 更新知识库索引...")
        self.index_updater.update_index()

        # 显示转录内容（如果配置了）
        if self.config['output']['show_transcript']:
            print(f"\n{'='*60}")
            print(f"📝 转录内容预览：")
            print(f"{'='*60}")
            print(transcript)
            print(f"{'='*60}")

        # 完成总结
        print(f"\n{'='*60}")
        print(f"✅ 处理完成！")
        print(f"{'='*60}")
        print(f"📄 知识条目: {kb_path}")
        print(f"🏷️  主题分类: {topic}")
        print(f"💡 下一步：可以用 Claude Code 进一步完善知识条目内容")
        print(f"{'='*60}\n")

        return kb_path


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("用法: python3 simple_analyze.py <视频文件路径> [作者名称]")
        print("示例: python3 simple_analyze.py ./video.mp4")
        print("示例: python3 simple_analyze.py ./video.mp4 \"AI绘画老王\"")
        sys.exit(1)

    video_path = Path(sys.argv[1])

    if not video_path.exists():
        print(f"❌ 错误: 文件不存在 - {video_path}")
        sys.exit(1)

    # 可选参数：作者名称
    author = sys.argv[2] if len(sys.argv) > 2 else "未知"

    # 创建分析器
    analyzer = DouyinVideoAnalyzer()

    # 处理视频
    analyzer.process_video(video_path, author)


if __name__ == '__main__':
    main()
