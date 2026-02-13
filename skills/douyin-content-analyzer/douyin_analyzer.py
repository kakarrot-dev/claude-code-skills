#!/usr/bin/env python3
"""
抖音视频内容分析工具
自动下载视频、提取音频、调用 POE API 分析内容，输出 markdown 总结
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime
import requests


class DouyinAnalyzer:
    def __init__(self, poe_api_key=None):
        self.poe_api_key = poe_api_key or os.getenv('POE_API_KEY')
        self.output_dir = Path('./douyin_analysis')
        self.output_dir.mkdir(exist_ok=True)

    def download_user_videos(self, user_url, max_videos=10):
        """下载抖音用户的视频"""
        print(f"📥 开始下载抖音作者视频: {user_url}")
        print(f"   最多下载 {max_videos} 个视频\n")

        download_dir = self.output_dir / 'videos'
        download_dir.mkdir(exist_ok=True)

        # 使用 yt-dlp 下载抖音视频
        cmd = [
            'python3', '-m', 'yt_dlp',
            '--playlist-end', str(max_videos),
            '--output', str(download_dir / '%(title)s.%(ext)s'),
            '--write-info-json',  # 保存视频信息
            '--write-thumbnail',  # 保存缩略图
            '--format', 'best',
            user_url
        ]

        try:
            subprocess.run(cmd, check=True)
            # 获取下载的视频列表
            videos = list(download_dir.glob('*.mp4')) + list(download_dir.glob('*.webm'))
            print(f"✅ 成功下载 {len(videos)} 个视频\n")
            return videos
        except subprocess.CalledProcessError as e:
            print(f"❌ 下载失败: {e}")
            return []

    def extract_audio(self, video_path):
        """从视频中提取音频"""
        audio_path = video_path.with_suffix('.mp3')

        if audio_path.exists():
            print(f"   ⏭️  音频已存在: {audio_path.name}")
            return audio_path

        print(f"   🎙️  提取音频: {video_path.name}")

        cmd = [
            'ffmpeg',
            '-i', str(video_path),
            '-vn',  # 不处理视频
            '-acodec', 'libmp3lame',
            '-q:a', '2',  # 音质
            '-y',  # 覆盖
            str(audio_path)
        ]

        try:
            subprocess.run(cmd, check=True, capture_output=True)
            return audio_path
        except subprocess.CalledProcessError:
            print(f"   ⚠️  音频提取失败")
            return None

    def transcribe_with_poe(self, audio_path):
        """使用 POE API 转录音频"""
        print(f"   🤖 使用 POE API 转录音频...")

        # 这里需要根据您的 POE API 具体用法调整
        # POE 可能不直接支持音频，需要先用其他方式转文字，然后用 POE 总结

        # 方案1: 如果 POE 支持音频输入
        # 方案2: 先用 Whisper 本地转文字，再用 POE 总结（推荐）

        # 使用 Whisper 转录（需要安装: pip install openai-whisper）
        try:
            import whisper
            model = whisper.load_model("base")  # 可选: tiny, base, small, medium, large
            result = model.transcribe(str(audio_path), language='zh')
            transcript = result['text']
            print(f"   ✅ 转录完成，文本长度: {len(transcript)} 字符")
            return transcript
        except ImportError:
            print("   ⚠️  需要安装 whisper: pip install openai-whisper")
            return None

    def analyze_with_poe(self, transcript, video_info):
        """使用 POE API 分析内容并生成总结"""
        print(f"   🧠 使用 POE API 分析内容...")

        prompt = f"""请分析以下抖音视频的内容，并生成结构化的 markdown 总结。

视频标题: {video_info.get('title', '未知')}
视频时长: {video_info.get('duration', 0)} 秒

视频文字内容:
{transcript}

请按以下格式输出 markdown 总结:

## 📌 核心主题
（一句话概括视频主题）

## 📝 主要内容
（列出3-5个要点）

## 💡 关键信息
（提炼重点信息、数据、观点等）

## 🏷️ 适合人群
（这个视频适合谁看）

请直接输出 markdown 格式，不要额外解释。
"""

        if not self.poe_api_key:
            print("   ⚠️  POE_API_KEY 未设置，返回原始文本")
            return self._generate_fallback_summary(transcript, video_info)

        try:
            # 使用 POE API（这里需要根据实际 API 调整）
            # POE 的官方 API: https://developer.poe.com/
            response = self._call_poe_api(prompt)
            return response
        except Exception as e:
            print(f"   ⚠️  POE API 调用失败: {e}")
            return self._generate_fallback_summary(transcript, video_info)

    def _call_poe_api(self, prompt):
        """调用 POE API"""
        # POE API 示例（需要根据实际情况调整）
        # 如果使用 poe-api-wrapper: https://github.com/snowby666/poe-api-wrapper

        try:
            from poe_api_wrapper import PoeApi
            client = PoeApi(self.poe_api_key)

            # 使用 Claude 或其他模型
            response = ""
            for chunk in client.send_message("claude-3-5-sonnet", prompt):
                response += chunk["text"]

            return response
        except ImportError:
            # 如果使用 REST API
            headers = {
                'Authorization': f'Bearer {self.poe_api_key}',
                'Content-Type': 'application/json'
            }

            data = {
                'query': prompt,
                'bot': 'claude-3-5-sonnet'  # 或其他模型
            }

            # 这里需要根据实际 POE API 端点调整
            print("   ⚠️  请配置正确的 POE API 调用方式")
            raise NotImplementedError("需要配置 POE API")

    def _generate_fallback_summary(self, transcript, video_info):
        """生成基础总结（当 API 不可用时）"""
        return f"""## 📹 {video_info.get('title', '未知标题')}

**时长**: {video_info.get('duration', 0)} 秒

## 📝 视频文字内容

{transcript}

---
*注: 此为原始转录文本，未经 AI 分析总结*
"""

    def process_video(self, video_path):
        """处理单个视频"""
        print(f"\n{'='*60}")
        print(f"🎬 处理视频: {video_path.name}")
        print(f"{'='*60}")

        # 读取视频信息
        info_path = video_path.with_suffix('.info.json')
        video_info = {}
        if info_path.exists():
            with open(info_path, 'r', encoding='utf-8') as f:
                video_info = json.load(f)

        # 1. 提取音频
        audio_path = self.extract_audio(video_path)
        if not audio_path:
            return None

        # 2. 转录音频
        transcript = self.transcribe_with_poe(audio_path)
        if not transcript:
            return None

        # 3. AI 分析总结
        summary = self.analyze_with_poe(transcript, video_info)

        # 4. 保存 markdown
        output_path = self.output_dir / f"{video_path.stem}.md"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(summary)

        print(f"   ✅ 总结已保存: {output_path}")
        return output_path

    def generate_index(self, summaries):
        """生成汇总索引"""
        index_path = self.output_dir / 'README.md'

        content = f"""# 抖音视频内容分析汇总

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**视频数量**: {len(summaries)}

---

"""
        for i, summary_path in enumerate(summaries, 1):
            if summary_path:
                content += f"{i}. [{summary_path.stem}]({summary_path.name})\n"

        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"\n📋 汇总索引已生成: {index_path}")
        return index_path


def main():
    import argparse

    parser = argparse.ArgumentParser(description='抖音视频内容分析工具')
    parser.add_argument('url', help='抖音作者主页链接')
    parser.add_argument('--max', type=int, default=10, help='最多下载视频数量（默认10）')
    parser.add_argument('--api-key', help='POE API Key（或设置环境变量 POE_API_KEY）')

    args = parser.parse_args()

    # 初始化分析器
    analyzer = DouyinAnalyzer(poe_api_key=args.api_key)

    # 下载视频
    videos = analyzer.download_user_videos(args.url, args.max)

    if not videos:
        print("❌ 没有视频可处理")
        return

    # 处理每个视频
    summaries = []
    for video in videos:
        summary_path = analyzer.process_video(video)
        summaries.append(summary_path)

    # 生成索引
    analyzer.generate_index(summaries)

    print(f"\n{'='*60}")
    print(f"✅ 全部完成！共分析 {len(summaries)} 个视频")
    print(f"📁 结果目录: {analyzer.output_dir.absolute()}")
    print(f"{'='*60}")


if __name__ == '__main__':
    main()
