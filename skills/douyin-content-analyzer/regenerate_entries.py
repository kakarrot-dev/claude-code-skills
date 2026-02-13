#!/usr/bin/env python3
"""
重新生成知识库条目（使用已有的转录文本）
避免重新转录，节省时间
"""

import yaml
from pathlib import Path
from knowledge_generator import KnowledgeGenerator
from topic_detector import TopicDetector
from index_updater import IndexUpdater


def main():
    print("=" * 60)
    print("🔄 重新生成知识库条目")
    print("=" * 60)

    # 加载配置
    with open('config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    # 初始化模块
    kg = KnowledgeGenerator()
    td = TopicDetector()
    iu = IndexUpdater()

    # 获取所有转录文件
    transcript_dir = Path('./douyin_analysis')
    if not transcript_dir.exists():
        print("❌ 转录目录不存在")
        return

    transcript_files = list(transcript_dir.glob('*-转录.txt'))
    total = len(transcript_files)

    print(f"📊 发现 {total} 个转录文件\n")

    # 下载目录
    downloads_dir = Path.home() / 'Downloads'
    author = "刺猬星球super-i"

    success_count = 0
    fail_count = 0

    for idx, transcript_file in enumerate(transcript_files, 1):
        # 从转录文件名提取原始视频文件名
        video_name = transcript_file.stem.replace('-转录', '')

        print(f"[{idx}/{total}] {video_name[:50]}...")

        # 读取转录文本
        try:
            with open(transcript_file, 'r', encoding='utf-8') as f:
                transcript = f.read()
        except Exception as e:
            print(f"   ❌ 读取转录文件失败: {e}")
            fail_count += 1
            continue

        # 查找对应的视频文件
        video_path = downloads_dir / f"{video_name}.mp4"
        if not video_path.exists():
            # 尝试查找相似的文件
            possible_files = list(downloads_dir.glob(f"{video_name[:20]}*.mp4"))
            if possible_files:
                video_path = possible_files[0]
            else:
                print(f"   ⚠️  视频文件未找到，使用转录文件名作为参考")
                # 创建一个虚拟路径
                video_path = Path(f"{video_name}.mp4")

        # 识别主题
        topic, _ = td.detect_topic(transcript)

        # 生成知识条目
        try:
            kb_path = kg.create_knowledge_entry(
                video_path,
                transcript,
                topic,
                author
            )
            print(f"   ✅ 已保存: {topic}/")
            success_count += 1
        except Exception as e:
            print(f"   ❌ 生成失败: {e}")
            fail_count += 1

    print("\n" + "=" * 60)
    print("📊 更新索引...")
    iu.update_index()
    print("✅ 索引已更新")

    print("\n" + "=" * 60)
    print("✅ 重新生成完成！")
    print("=" * 60)
    print(f"成功: {success_count} 个")
    print(f"失败: {fail_count} 个")
    print(f"总计: {total} 个")
    print("=" * 60)


if __name__ == '__main__':
    main()
