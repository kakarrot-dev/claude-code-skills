#!/usr/bin/env python3
"""
批量视频智能分析器 v3.0（简化优化版）
- 支持目录批量处理
- 进度跟踪
- 错误处理
- 统计报告
"""

import sys
from pathlib import Path
from smart_analyze import SmartVideoAnalyzer


def batch_analyze(directory: Path, author: str = "未知"):
    """批量分析目录中的所有视频

    Args:
        directory: 视频目录
        author: 作者名称
    """
    print("=" * 60)
    print("📹 批量视频智能分析 v3.0")
    print("=" * 60)

    # 查找所有视频文件
    video_extensions = ['.mp4', '.mov', '.avi', '.mkv', '.MP4', '.MOV']
    videos = []

    for ext in video_extensions:
        videos.extend(directory.glob(f'*{ext}'))

    total = len(videos)

    if total == 0:
        print(f"❌ 在目录 {directory} 中未找到视频文件")
        return

    print(f"目录: {directory}")
    print(f"作者: {author}")
    print(f"视频数量: {total}")
    print("=" * 60)
    print()

    # 创建分析器
    analyzer = SmartVideoAnalyzer()

    success_count = 0
    fail_count = 0

    # 逐个处理
    for idx, video_path in enumerate(videos, 1):
        print(f"\n[{idx}/{total}]\n")

        result = analyzer.analyze_video(video_path, author)

        if result:
            success_count += 1
        else:
            fail_count += 1

        print()

    # 最终统计
    print("\n" + "=" * 60)
    print("✅ 批量分析完成！")
    print("=" * 60)
    print(f"成功: {success_count} 个")
    print(f"失败: {fail_count} 个")
    print(f"总计: {total} 个")
    print("=" * 60)


def main():
    """主函数"""
    if len(sys.argv) < 2:
        print("=" * 60)
        print("📹 批量视频智能分析器 v3.0（简化优化版）")
        print("=" * 60)
        print("\n用法:")
        print("  python3 batch_smart_analyze.py <视频目录> [作者名]")
        print("\n示例:")
        print("  python3 batch_smart_analyze.py ~/Downloads \"刺猬星球super-i\"")
        print("\n核心特性:")
        print("  ✅ Whisper medium 模型（高精度转录）")
        print("  ✅ 自动简繁转换")
        print("  ✅ 智能标点恢复")
        print("  ✅ Obsidian 优化格式")
        print("  ✅ 待完善框架（用户友好）")
        print("=" * 60)
        sys.exit(1)

    # 解析参数
    directory = Path(sys.argv[1])
    author = sys.argv[2] if len(sys.argv) > 2 else "未知"

    # 检查目录
    if not directory.exists():
        print(f"❌ 错误: 目录不存在 - {directory}")
        sys.exit(1)

    if not directory.is_dir():
        print(f"❌ 错误: 不是目录 - {directory}")
        sys.exit(1)

    # 批量处理
    batch_analyze(directory, author)


if __name__ == '__main__':
    main()
