#!/usr/bin/env python3
"""
本地视频分析脚本 - 分析已下载的抖音视频
"""

import sys
from pathlib import Path
from douyin_analyzer import DouyinAnalyzer

def main():
    if len(sys.argv) < 2:
        print("用法: python3 analyze_local.py <视频文件路径>")
        print("示例: python3 analyze_local.py ./videos/my_video.mp4")
        sys.exit(1)

    video_path = Path(sys.argv[1])

    if not video_path.exists():
        print(f"❌ 错误: 文件不存在 - {video_path}")
        sys.exit(1)

    print(f"🎬 开始分析本地视频: {video_path.name}\n")

    # 读取 POE API Key
    import os
    from dotenv import load_dotenv
    load_dotenv()

    poe_api_key = os.getenv('POE_API_KEY')
    if not poe_api_key or poe_api_key == 'your_poe_api_key_here':
        print("⚠️  警告: POE_API_KEY 未配置，将只进行转录，不进行 AI 分析")
        poe_api_key = None

    # 创建分析器
    analyzer = DouyinAnalyzer(poe_api_key=poe_api_key)

    # 处理视频
    summary_path = analyzer.process_video(video_path)

    if summary_path:
        print(f"\n{'='*60}")
        print(f"✅ 分析完成！")
        print(f"📄 总结文件: {summary_path}")
        print(f"{'='*60}")

        # 显示总结内容
        print(f"\n📝 内容预览：\n")
        with open(summary_path, 'r', encoding='utf-8') as f:
            print(f.read())
    else:
        print(f"\n❌ 分析失败")

if __name__ == '__main__':
    main()
