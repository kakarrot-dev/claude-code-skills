#!/usr/bin/env python3
"""
Obsidian 格式知识库生成器（简化优化版 v3.0）

设计理念：
- 保证核心价值：高质量转录 + 完整保存
- 简化自动提取：避免低质量内容
- 优化用户体验：提供清晰框架，方便完善

核心改进：
- ✅ 突出原始转录（最有价值的部分）
- ✅ 保留必要元数据和结构
- ✅ 移除不稳定的自动提取
- ✅ 提供完善指引
"""

import yaml
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import hashlib
import re


class ObsidianKnowledgeGenerator:
    """Obsidian 格式知识库生成器 v3.0（简化优化版）"""

    def __init__(self, config_path: str = "config.yaml"):
        """初始化生成器"""
        self.config = self._load_config(config_path)
        self.kb_root = Path(self.config['knowledge_base']['root_path'])

    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def generate_video_id(self, video_path: Path) -> str:
        """生成视频ID"""
        hash_obj = hashlib.md5(video_path.name.encode())
        return hash_obj.hexdigest()[:8]

    def sanitize_title(self, title: str) -> str:
        """清理并优化标题"""
        # 移除常见前缀
        title = re.sub(r'^(邪修！|小白必看！|学！|进阶！|禁术！|超简单！)', '', title)

        # 提取核心内容（通常在前 30-40 字）
        if len(title) > 40:
            # 尝试在合适的位置截断
            for i in range(35, min(45, len(title))):
                if title[i] in ['！', '？', '。', ' ', '，']:
                    title = title[:i+1].rstrip('，')
                    break
            else:
                title = title[:40]

        # 移除文件名不允许的字符
        title = title.replace('/', '-').replace('\\', '-')
        title = title.replace(':', '').replace('*', '').replace('?', '')
        title = title.replace('"', '').replace('<', '').replace('>', '')
        title = title.replace('|', '').strip()

        return title

    def extract_tags(self, topic: str, transcript: str) -> List[str]:
        """提取标签（基于主题和内容关键词）"""
        tags = [topic]

        # 基于内容的标签映射
        keyword_tags = {
            '光线': '光线控制',
            '布光': '光线控制',
            '提示词': '提示词技巧',
            'prompt': '提示词技巧',
            '镜头': '镜头语言',
            '构图': '构图技巧',
            '人物': '人物设计',
            '一致性': '角色一致性',
            '工作流': 'ComfyUI工作流',
            'comfyui': 'ComfyUI工作流',
            'json': 'JSON生图',
            '真实感': '真实感提升',
            '氛围': '氛围营造',
            '风格': '风格设计',
            '反推': '反推技巧',
            '参数': '参数优化',
        }

        transcript_lower = transcript.lower()
        for keyword, tag in keyword_tags.items():
            if keyword in transcript_lower and tag not in tags:
                tags.append(tag)

        return tags[:6]  # 最多 6 个标签

    def extract_tools(self, transcript: str) -> List[str]:
        """提取提到的工具（相对准确）"""
        tools_keywords = {
            'Stable Diffusion': ['stable diffusion', 'sd', 'sdxl'],
            'Flux': ['flux'],
            'Midjourney': ['midjourney', 'mj'],
            'ComfyUI': ['comfyui', 'comfy'],
            'Sora': ['sora'],
            'Runway': ['runway'],
            'Pika': ['pika'],
            'LoRA': ['lora'],
            'ControlNet': ['controlnet'],
            'Cinema Studio': ['cinema studio', 'synomestudio'],
        }

        found_tools = []
        transcript_lower = transcript.lower()

        for tool_name, keywords in tools_keywords.items():
            if any(kw in transcript_lower for kw in keywords):
                found_tools.append(tool_name)

        return found_tools

    def generate_frontmatter(
        self,
        title: str,
        author: str,
        topic: str,
        tags: List[str],
        video_id: str,
        video_filename: str
    ) -> str:
        """生成 Front Matter"""
        now = datetime.now()

        frontmatter = {
            'title': title,
            'date': now.strftime('%Y-%m-%d'),
            'created': now.strftime('%Y-%m-%d %H:%M'),
            'author': author,
            'source': '抖音视频',
            'tags': tags,
            'topic': topic,
            'video_id': video_id,
            'video_file': video_filename,
            'status': '待完善',
            'type': 'AI学习笔记'
        }

        yaml_str = yaml.dump(
            frontmatter,
            allow_unicode=True,
            default_flow_style=False,
            sort_keys=False
        )

        return f"---\n{yaml_str}---\n\n"

    def generate_knowledge_entry(
        self,
        title: str,
        author: str,
        topic: str,
        video_path: Path,
        transcript: str,
        tools: Optional[List[str]] = None
    ) -> str:
        """生成简化优化的知识条目

        新策略：
        - 保留高质量转录（核心价值）
        - 提供清晰框架（待完善）
        - 移除低质量自动提取
        """
        video_id = self.generate_video_id(video_path)
        tags = self.extract_tags(topic, transcript)

        # 生成 Front Matter
        content = self.generate_frontmatter(
            title, author, topic, tags, video_id, video_path.name
        )

        # 标题
        content += f"# {title}\n\n"

        # 快速概览（只显示基本信息）
        content += f"> [!info] 视频信息\n"
        content += f"> **来源：** 抖音视频 - {author}\n"
        content += f"> **主题：** {topic}\n"
        if tools:
            content += f"> **提到的工具：** {' | '.join(tools)}\n"
        content += f"> **转录长度：** {len(transcript)} 字\n"
        content += "\n"

        # 内容概述（待完善）
        content += "## 📝 内容概述\n\n"
        content += "> 💡 **待完善提示：**\n"
        content += "> 观看原始转录后，用 2-3 句话总结视频的核心内容。\n\n"
        content += "（在此处填写概述）\n\n"

        # 核心知识点（待完善）
        content += "## 📌 核心知识点\n\n"
        content += "> 💡 **待完善提示：**\n"
        content += "> 提取视频中的 3-5 个关键知识点或技巧。\n\n"
        content += "1. \n"
        content += "2. \n"
        content += "3. \n\n"

        # 实用技巧（待完善）
        content += "## 🎯 实用技巧\n\n"
        content += "> 💡 **待完善提示：**\n"
        content += "> 提取可直接应用的操作技巧或方法。\n\n"
        content += "- [ ] \n"
        content += "- [ ] \n"
        content += "- [ ] \n\n"

        # 提示词记录（如适用）
        content += "## 📋 提示词与参数\n\n"
        content += "> 💡 **待完善提示：**\n"
        content += "> 如果视频中提到了具体的提示词、参数或设置，在此记录。\n\n"
        content += "（如适用）\n\n"

        # 原始转录（核心价值 - 放在显著位置）
        content += "## 📄 完整转录文本\n\n"
        content += "> [!note] 语音转文字\n"
        content += "> 以下是使用 Whisper AI 自动转录的完整文本（已转换为简体中文）。\n"
        content += "> 可能存在个别错误，但整体内容完整准确。\n\n"
        content += f"{transcript}\n\n"

        # 页脚
        content += "---\n\n"
        content += f"**相关笔记：** [[{topic}]] | [[AI学习资源]]\n\n"
        content += "*📌 提示：完善此笔记后，请将 Front Matter 中的 status 改为「已完善」*\n"

        return content

    def save_to_knowledge_base(
        self,
        content: str,
        title: str,
        topic: str,
        video_id: str
    ) -> Path:
        """保存到知识库"""
        # 确保主题目录存在
        topic_dir = self.kb_root / topic
        topic_dir.mkdir(parents=True, exist_ok=True)

        # 生成文件名
        safe_title = self.sanitize_title(title)
        filename = f"dy-{video_id}-{safe_title}.md"

        # 保存文件
        output_path = topic_dir / filename
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return output_path


def main():
    """测试生成器"""
    import sys

    if len(sys.argv) < 2:
        print("用法: python3 obsidian_generator.py <测试标题>")
        sys.exit(1)

    generator = ObsidianKnowledgeGenerator()

    test_title = sys.argv[1]
    test_transcript = "这是测试转录文本，包含了关于光线控制、Stable Diffusion 和 ComfyUI 的内容。视频讲解了如何使用提示词来控制 AI 绘画的光线效果。"

    content = generator.generate_knowledge_entry(
        title=test_title,
        author="刺猬星球super-i",
        topic="AI绘画",
        video_path=Path("test.mp4"),
        transcript=test_transcript,
        tools=["Stable Diffusion", "ComfyUI"]
    )

    print(content)


if __name__ == '__main__':
    main()
