#!/usr/bin/env python3
"""
批量分析目录下的所有视频
用法: python3 batch_analyze.py [视频目录] [作者名]
"""

import sys
from pathlib import Path
from simple_analyze import DouyinVideoAnalyzer


def batch_analyze(video_dir: Path, author_name: str = "未知"):
    """批量分析目录下的所有视频

    Args:
        video_dir: 视频目录
        author_name: 作者名称
    """
    # 查找所有视频文件
    video_files = []
    for ext in ['*.mp4', '*.MP4', '*.mov', '*.MOV', '*.avi', '*.AVI']:
        video_files.extend(video_dir.glob(ext))

    video_files = sorted(video_files)

    if not video_files:
        print(f"\n❌ 未在 {video_dir} 找到视频文件")
        return

    print(f"\n{'='*60}")
    print(f"📹 批量视频分析")
    print(f"{'='*60}")
    print(f"目录: {video_dir}")
    print(f"作者: {author_name}")
    print(f"视频数量: {len(video_files)}")
    print(f"{'='*60}\n")

    # 创建分析器
    analyzer = DouyinVideoAnalyzer()

    # 处理每个视频
    success_count = 0
    fail_count = 0

    for i, video_file in enumerate(video_files, 1):
        print(f"\n[{i}/{len(video_files)}]")

        try:
            kb_path = analyzer.process_video(video_file, author_name)
            if kb_path:
                success_count += 1
            else:
                fail_count += 1
        except Exception as e:
            print(f"   ⚠️  处理失败: {e}")
            fail_count += 1

    # 总结
    print(f"\n{'='*60}")
    print(f"✅ 批量分析完成！")
    print(f"{'='*60}")
    print(f"成功: {success_count} 个")
    print(f"失败: {fail_count} 个")
    print(f"总计: {len(video_files)} 个")
    print(f"{'='*60}\n")


def main():
    if len(sys.argv) < 2:
        print("用法: python3 batch_analyze.py <视频目录> [作者名]")
        print("\n示例:")
        print("  python3 batch_analyze.py ./downloads/刺猬星球super-i/ \"刺猬星球super-i\"")
        print("  python3 batch_analyze.py ~/Downloads/douyin_videos/ \"作者名\"")
        sys.exit(1)

    video_dir = Path(sys.argv[1])

    if not video_dir.exists():
        print(f"❌ 错误: 目录不存在 - {video_dir}")
        sys.exit(1)

    if not video_dir.is_dir():
        print(f"❌ 错误: 不是目录 - {video_dir}")
        sys.exit(1)

    author_name = sys.argv[2] if len(sys.argv) > 2 else "未知"

    batch_analyze(video_dir, author_name)


if __name__ == '__main__':
    main()
