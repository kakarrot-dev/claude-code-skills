#!/usr/bin/env python3
"""
Whisper API 通用封装
提供音频转录功能
"""
import subprocess
import sys
from pathlib import Path
from typing import Optional


class WhisperClient:
    """Whisper 转录客户端"""

    def __init__(self, model: str = "base"):
        """
        初始化 Whisper 客户端

        Args:
            model: Whisper 模型大小 (tiny, base, small, medium, large)
        """
        self.model = model
        self._check_dependencies()

    def _check_dependencies(self):
        """检查依赖是否安装"""
        try:
            import whisper
        except ImportError:
            print("请安装 Whisper：pip install openai-whisper")
            sys.exit(1)

    def extract_audio(self, video_path: Path, audio_path: Path) -> bool:
        """
        从视频提取音频

        Args:
            video_path: 视频文件路径
            audio_path: 输出音频路径

        Returns:
            是否成功
        """
        try:
            cmd = [
                "ffmpeg", "-i", str(video_path),
                "-vn", "-acodec", "pcm_s16le",
                "-ar", "16000", "-ac", "1",
                str(audio_path), "-y"
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError as e:
            print(f"音频提取失败：{e}")
            return False
        except FileNotFoundError:
            print("错误：未找到 ffmpeg，请安装：brew install ffmpeg")
            return False

    def transcribe(self, audio_path: Path, language: str = "zh") -> Optional[str]:
        """
        转录音频为文本

        Args:
            audio_path: 音频文件路径
            language: 语言代码 (zh, en, etc.)

        Returns:
            转录文本，失败返回 None
        """
        try:
            import whisper
            model = whisper.load_model(self.model)
            result = model.transcribe(str(audio_path), language=language)
            return result["text"]
        except Exception as e:
            print(f"转录失败：{e}")
            return None

    def transcribe_video(
        self,
        video_path: Path,
        language: str = "zh",
        keep_audio: bool = False
    ) -> Optional[str]:
        """
        直接从视频转录文本

        Args:
            video_path: 视频文件路径
            language: 语言代码
            keep_audio: 是否保留提取的音频文件

        Returns:
            转录文本，失败返回 None
        """
        audio_path = video_path.with_suffix(".wav")

        # 提取音频
        if not self.extract_audio(video_path, audio_path):
            return None

        # 转录
        text = self.transcribe(audio_path, language)

        # 清理临时文件
        if not keep_audio and audio_path.exists():
            audio_path.unlink()

        return text
