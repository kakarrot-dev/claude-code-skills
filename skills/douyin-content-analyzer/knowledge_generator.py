#!/usr/bin/env python3
"""
知识库生成模块
功能：
- 生成符合统一模板的 Markdown 知识条目
- 输出到 OneDrive 知识库对应主题目录
- 自动创建目录结构
"""

import yaml
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
import hashlib


class KnowledgeGenerator:
    """知识库生成器"""

    def __init__(self, config_path: str = "config.yaml"):
        """初始化知识库生成器

        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        self.kb_root = Path(self.config['knowledge_base']['root_path'])
        self.filename_format = self.config['knowledge_base']['filename_format']

    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def generate_video_id(self, video_path: Path) -> str:
        """生成视频ID（基于文件名哈希）

        Args:
            video_path: 视频文件路径

        Returns:
            8位视频ID
        """
        # 使用文件名生成唯一ID
        hash_obj = hashlib.md5(video_path.name.encode())
        return hash_obj.hexdigest()[:8]

    def sanitize_title(self, title: str, max_length: int = 30) -> str:
        """清理标题（移除特殊字符，限制长度）

        Args:
            title: 原始标题
            max_length: 最大长度

        Returns:
            清理后的标题
        """
        # 移除特殊字符
        title = title.replace("/", "-").replace("\\", "-")
        title = title.replace(":", "").replace("*", "")
        title = title.replace("?", "").replace('"', "")
        title = title.replace("<", "").replace(">", "")
        title = title.replace("|", "")

        # 限制长度
        if len(title) > max_length:
            title = title[:max_length]

        return title.strip()

    def generate_knowledge_entry(
        self,
        video_path: Path,
        transcript: str,
        topic: str,
        author: str = "未知",
        summary: Optional[str] = None
    ) -> str:
        """生成知识库条目内容

        Args:
            video_path: 视频文件路径
            transcript: 转录文本
            topic: 主题分类
            author: 作者名称
            summary: AI 生成的总结（可选）

        Returns:
            Markdown 格式的知识条目
        """
        video_id = self.generate_video_id(video_path)
        video_name = video_path.stem
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        datetime_str = now.strftime("%Y-%m-%d %H:%M")

        # 构建 Markdown 内容
        content = f"""# {video_name}

## 基本信息

- 来源：抖音视频（本地分析）
- 作者：{author}
- 视频文件：{video_path.name}
- 视频ID：{video_id}
- 主题分类：{topic}
- 添加日期：{datetime_str}

## 内容概述

"""
        if summary:
            content += f"{summary}\n\n"
        else:
            content += "（待 Claude Code 分析生成）\n\n"

        content += f"""## 核心知识点

（待 Claude Code 提取）

## 提示词与参数记录

（如果视频中提到了 AI 工具的具体提示词、参数、工作流，在这里完整记录）

### 使用的工具/模型

（待补充）

### 提示词原文

**正向提示词：**
```text
（待提取）
```

**反向提示词：**
```text
（待提取）
```

### 关键参数设置

| 参数名 | 值 | 说明 |
|--------|-----|------|
| （待补充） | - | - |

## 实用技巧总结

（待 Claude Code 总结）

## 原始转录文本

<details>
<summary>展开查看完整语音转文字内容</summary>

{transcript}

</details>

---

*本文档由 Claude Code douyin-content-analyzer 自动生成*
*来源：抖音视频（本地） | 处理时间：{datetime_str}*
"""
        return content

    def save_to_knowledge_base(
        self,
        content: str,
        video_path: Path,
        topic: str
    ) -> Path:
        """保存知识条目到 OneDrive 知识库

        Args:
            content: Markdown 内容
            video_path: 视频文件路径
            topic: 主题分类

        Returns:
            保存的文件路径
        """
        # 确保主题目录存在
        topic_dir = self.kb_root / topic
        topic_dir.mkdir(parents=True, exist_ok=True)

        # 生成文件名
        video_id = self.generate_video_id(video_path)
        short_title = self.sanitize_title(video_path.stem)
        filename = f"dy-{video_id}-{short_title}.md"

        # 保存文件
        output_path = topic_dir / filename

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return output_path

    def create_knowledge_entry(
        self,
        video_path: Path,
        transcript: str,
        topic: str,
        author: str = "未知",
        summary: Optional[str] = None
    ) -> Path:
        """创建并保存知识库条目（一键完成）

        Args:
            video_path: 视频文件路径
            transcript: 转录文本
            topic: 主题分类
            author: 作者名称
            summary: AI 生成的总结（可选）

        Returns:
            保存的文件路径
        """
        # 生成内容
        content = self.generate_knowledge_entry(
            video_path, transcript, topic, author, summary
        )

        # 保存到知识库
        output_path = self.save_to_knowledge_base(content, video_path, topic)

        return output_path


def main():
    """测试知识库生成功能"""
    import sys

    if len(sys.argv) < 2:
        print("用法: python3 knowledge_generator.py <视频文件路径>")
        sys.exit(1)

    video_path = Path(sys.argv[1])

    if not video_path.exists():
        print(f"❌ 视频文件不存在: {video_path}")
        sys.exit(1)

    generator = KnowledgeGenerator()

    # 测试生成
    test_transcript = "这是一个测试转录文本，包含 Flux、Stable Diffusion 等关键词。"
    output_path = generator.create_knowledge_entry(
        video_path,
        test_transcript,
        "AI绘画",
        "测试作者"
    )

    print(f"✅ 测试成功！")
    print(f"📄 知识条目已保存: {output_path}")


if __name__ == '__main__':
    main()
