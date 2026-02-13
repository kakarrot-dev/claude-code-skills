#!/usr/bin/env python3
"""
索引更新模块
功能：
- 智能更新 OneDrive 知识库的 index.md
- 支持多来源合并（不覆盖其他 skill 的条目）
- 按主题和来源双维度组织
"""

import yaml
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import re


class IndexUpdater:
    """索引更新器"""

    def __init__(self, config_path: str = "config.yaml"):
        """初始化索引更新器

        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        self.kb_root = Path(self.config['knowledge_base']['root_path'])
        self.index_file = self.kb_root / self.config['knowledge_base']['index_file']

    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def scan_knowledge_base(self) -> Dict[str, List[Dict]]:
        """扫描知识库，按主题分类所有条目

        Returns:
            {主题: [条目列表]}
        """
        if not self.kb_root.exists():
            return {}

        entries_by_topic = {}

        # 遍历所有主题目录
        for topic_dir in self.kb_root.iterdir():
            if not topic_dir.is_dir():
                continue

            topic_name = topic_dir.name
            entries = []

            # 扫描该主题下的所有 .md 文件（排除 index.md）
            for md_file in topic_dir.glob("*.md"):
                if md_file.name == "index.md":
                    continue

                # 提取文件信息
                entry = self._parse_entry_file(md_file, topic_name)
                if entry:
                    entries.append(entry)

            if entries:
                entries_by_topic[topic_name] = sorted(
                    entries,
                    key=lambda x: x['date'],
                    reverse=True  # 最新的在前
                )

        return entries_by_topic

    def _parse_entry_file(self, file_path: Path, topic: str) -> Optional[Dict]:
        """解析知识条目文件，提取元信息

        Args:
            file_path: 文件路径
            topic: 主题名称

        Returns:
            条目信息字典
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 提取标题（第一行的 # 标题）
            title_match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
            title = title_match.group(1) if title_match else file_path.stem

            # 提取来源
            source_match = re.search(r'- 来源：(.+)$', content, re.MULTILINE)
            source = source_match.group(1) if source_match else "未知"

            # 提取作者
            author_match = re.search(r'- 作者：(.+)$', content, re.MULTILINE)
            author = author_match.group(1) if author_match else "未知"

            # 提取添加日期
            date_match = re.search(r'- 添加日期：(.+)$', content, re.MULTILINE)
            if date_match:
                date_str = date_match.group(1).strip()
                # 只取日期部分（YYYY-MM-DD）
                date = date_str.split()[0]
            else:
                # 使用文件修改时间
                date = datetime.fromtimestamp(file_path.stat().st_mtime).strftime("%Y-%m-%d")

            return {
                'title': title,
                'source': source,
                'author': author,
                'date': date,
                'file_path': f"./{topic}/{file_path.name}",
                'topic': topic
            }

        except Exception as e:
            print(f"   ⚠️  解析文件失败 {file_path}: {e}")
            return None

    def generate_index_content(self, entries_by_topic: Dict[str, List[Dict]]) -> str:
        """生成索引文件内容

        Args:
            entries_by_topic: 按主题分类的条目

        Returns:
            Markdown 格式的索引内容
        """
        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        # 统计数据
        total_entries = sum(len(entries) for entries in entries_by_topic.values())
        topic_count = len(entries_by_topic)

        # 统计抖音视频来源
        douyin_entries = []
        for entries in entries_by_topic.values():
            douyin_entries.extend([e for e in entries if 'douyin' in e['file_path'].lower() or 'dy-' in e['file_path']])

        # 构建索引内容
        content = f"""# 统一知识库索引

> 自动汇总的个人知识库，包含多个来源的学习资料
> 最后更新：{now}

## 📊 统计

- 总条目数：{total_entries}
- 主题分类：{topic_count} 个
- 来源：抖音视频、书籍、课程、其他来源

## 📚 按主题分类

"""

        # 按主题分类
        for topic in sorted(entries_by_topic.keys()):
            entries = entries_by_topic[topic]

            content += f"### {topic}\n\n"
            content += "| 序号 | 标题 | 来源 | 添加日期 |\n"
            content += "|------|------|------|----------|\n"

            for idx, entry in enumerate(entries, 1):
                # 简化来源显示
                source = entry['source'].replace("抖音视频（本地分析）", "抖音").replace("抖音视频（自动提取）", "抖音")
                if entry['author'] != "未知" and "抖音" in source:
                    source = f"抖音-{entry['author']}"

                content += f"| {idx} | [{entry['title']}]({entry['file_path']}) | {source} | {entry['date']} |\n"

            content += "\n"

        # 最近更新
        content += "## 📝 最近更新\n\n"
        content += "| 日期 | 标题 | 主题 | 来源 |\n"
        content += "|------|------|------|------|\n"

        # 收集所有条目并按日期排序
        all_entries = []
        for topic, entries in entries_by_topic.items():
            all_entries.extend(entries)

        all_entries.sort(key=lambda x: x['date'], reverse=True)

        # 显示最近10条
        for entry in all_entries[:10]:
            source = entry['source'].replace("抖音视频（本地分析）", "抖音")
            content += f"| {entry['date']} | [{entry['title']}]({entry['file_path']}) | {entry['topic']} | {source} |\n"

        content += "\n"

        # 按来源分类
        content += "## 🔍 按来源分类\n\n"

        if douyin_entries:
            content += f"### 抖音视频\n\n"
            content += f"- 总计：{len(douyin_entries)} 个条目\n"
            content += f"- 最近更新：{douyin_entries[0]['date'] if douyin_entries else 'N/A'}\n\n"

        content += """---

*本索引由 Claude Code 自动维护*
*支持的来源：douyin-content-analyzer (抖音), book-extractor (书籍), 等...*
"""

        return content

    def update_index(self) -> Path:
        """更新索引文件

        Returns:
            索引文件路径
        """
        print(f"\n   📊 扫描知识库...")

        # 扫描知识库
        entries_by_topic = self.scan_knowledge_base()

        if not entries_by_topic:
            print(f"   ⚠️  知识库为空，跳过索引更新")
            return None

        print(f"   ✓ 发现 {sum(len(e) for e in entries_by_topic.values())} 个条目")

        # 生成索引内容
        content = self.generate_index_content(entries_by_topic)

        # 保存索引文件
        self.kb_root.mkdir(parents=True, exist_ok=True)

        with open(self.index_file, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"   ✅ 索引已更新: {self.index_file}")

        return self.index_file


def main():
    """测试索引更新功能"""
    updater = IndexUpdater()
    index_path = updater.update_index()

    if index_path:
        print(f"\n✅ 索引更新成功！")
        print(f"📄 索引文件: {index_path}")


if __name__ == '__main__':
    main()
