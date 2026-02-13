#!/usr/bin/env python3
"""
智能增强知识库条目
- 优化标题
- 完善内容概述、核心知识点、实用技巧
- 提取提示词和参数
"""

import re
from pathlib import Path
from datetime import datetime


class ContentAnalyzer:
    """内容分析器 - 从转录文本中提取结构化信息"""

    def __init__(self):
        # 定义关键词模式
        self.tools_keywords = [
            'Flux', 'Stable Diffusion', 'Midjourney', 'ComfyUI',
            'Sora', 'Runway', 'Kling', 'LoRA', 'ControlNet',
            'Cinema Studio', 'JSON', 'Arri', 'Alexa'
        ]

        self.technique_keywords = [
            '光线', '光', '体积光', '反光', '布光',
            '构图', '镜头', '焦段', '景深',
            '提示词', '参数', '权重',
            '风格', '氛围', '情绪', '真实感',
            '人物一致性', '表情', '动作',
            '反推', '工作流'
        ]

    def extract_title(self, original_title: str, transcript: str) -> str:
        """提取优化的标题

        从原始标题中提取核心主题，去除冗余
        """
        # 移除常见的前缀
        title = original_title
        title = re.sub(r'^(邪修！|小白必看！|学！|进阶！|禁术！)', '', title)

        # 提取主要内容（通常在第一句）
        match = re.search(r'^([^。！？\s]{10,50})', title)
        if match:
            core = match.group(1)
            # 进一步简化
            core = re.sub(r'我发现.*?的是', '', core)
            core = re.sub(r'这些.*?是因为', '', core)
            return core

        # 如果太长，截取前30个字符
        if len(title) > 30:
            return title[:30] + '...'

        return title

    def extract_summary(self, transcript: str) -> str:
        """生成内容概述（2-3句话）"""
        # 清理转录文本
        text = transcript.replace('\n', ' ').strip()

        # 尝试提取前几句话
        sentences = re.split(r'[。！？]', text)
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]

        if len(sentences) >= 3:
            summary = '。'.join(sentences[:3]) + '。'
        elif len(sentences) >= 2:
            summary = '。'.join(sentences[:2]) + '。'
        elif len(sentences) >= 1:
            summary = sentences[0] + '。'
        else:
            # 如果没有句子分隔，取前100字
            summary = text[:100] + '...' if len(text) > 100 else text

        return summary

    def extract_key_points(self, transcript: str) -> list:
        """提取核心知识点（3-5个）"""
        points = []

        # 查找数字列举模式
        patterns = [
            r'第[一二三四五六七八九十]+[，、是](.{10,50})',
            r'[一二三四五六七八九十]+[是、](.{10,50})',
            r'\d+[、.](.{10,50})',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, transcript)
            if matches:
                points.extend([m.strip() for m in matches])
                if len(points) >= 5:
                    break

        # 如果没找到列举，提取包含技术关键词的句子
        if len(points) < 3:
            sentences = re.split(r'[。！？]', transcript)
            for sentence in sentences:
                if any(kw in sentence for kw in self.technique_keywords):
                    points.append(sentence.strip())
                    if len(points) >= 5:
                        break

        # 限制在3-5个要点
        return points[:5] if points else ['（转录内容较短，请查看原始转录文本）']

    def extract_techniques(self, transcript: str) -> list:
        """提取实用技巧"""
        techniques = []

        # 查找"要"、"需要"、"可以"等指导性语句
        patterns = [
            r'(你要.{10,50})',
            r'(需要.{10,50})',
            r'(可以.{10,50})',
            r'(要告诉.{10,50})',
            r'(记住.{10,50})',
        ]

        for pattern in patterns:
            matches = re.findall(pattern, transcript)
            techniques.extend([m.strip() for m in matches])

        # 去重并限制数量
        techniques = list(dict.fromkeys(techniques))[:5]

        return techniques if techniques else ['（详见原始转录文本）']

    def extract_tools_and_params(self, transcript: str) -> dict:
        """提取工具/模型和参数"""
        result = {
            'tools': [],
            'params': []
        }

        # 查找工具名称
        for tool in self.tools_keywords:
            if tool.lower() in transcript.lower():
                result['tools'].append(tool)

        # 查找参数相关的内容
        param_patterns = [
            r'(CFG.{0,20}\d+)',
            r'(步数.{0,10}\d+)',
            r'(权重.{0,10}\d+\.?\d*)',
            r'(分辨率.{0,10}\d+)',
        ]

        for pattern in param_patterns:
            matches = re.findall(pattern, transcript, re.IGNORECASE)
            result['params'].extend(matches)

        return result


def enhance_knowledge_entry(file_path: Path, analyzer: ContentAnalyzer) -> bool:
    """增强单个知识条目"""

    try:
        # 读取文件内容
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 提取转录文本
        transcript_match = re.search(
            r'<summary>展开查看完整语音转文字内容</summary>\n\n(.*?)\n\n</details>',
            content,
            re.DOTALL
        )

        if not transcript_match:
            print(f"   ⚠️  未找到转录文本")
            return False

        transcript = transcript_match.group(1).strip()

        # 提取原始标题
        title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
        if not title_match:
            return False

        original_title = title_match.group(1)

        # 分析内容
        new_title = analyzer.extract_title(original_title, transcript)
        summary = analyzer.extract_summary(transcript)
        key_points = analyzer.extract_key_points(transcript)
        techniques = analyzer.extract_techniques(transcript)
        tools_params = analyzer.extract_tools_and_params(transcript)

        # 更新标题
        content = content.replace(f'# {original_title}', f'# {new_title}', 1)

        # 更新内容概述
        content = re.sub(
            r'## 内容概述\n\n（待 Claude Code 分析生成）',
            f'## 内容概述\n\n{summary}',
            content
        )

        # 更新核心知识点
        key_points_text = '\n'.join([f'{i+1}. {point}' for i, point in enumerate(key_points)])
        content = re.sub(
            r'## 核心知识点\n\n（待 Claude Code 提取）',
            f'## 核心知识点\n\n{key_points_text}',
            content
        )

        # 更新实用技巧
        techniques_text = '\n'.join([f'- {tech}' for tech in techniques])
        content = re.sub(
            r'## 实用技巧总结\n\n（待 Claude Code 总结）',
            f'## 实用技巧总结\n\n{techniques_text}',
            content
        )

        # 更新工具/模型（如果有）
        if tools_params['tools']:
            tools_text = '、'.join(tools_params['tools'])
            content = re.sub(
                r'### 使用的工具/模型\n\n（待补充）',
                f'### 使用的工具/模型\n\n{tools_text}',
                content
            )

        # 写回文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return True

    except Exception as e:
        print(f"   ❌ 处理失败: {e}")
        return False


def main():
    print("=" * 60)
    print("🎨 智能增强知识库条目")
    print("=" * 60)

    analyzer = ContentAnalyzer()

    # 获取所有知识条目
    kb_root = Path.home() / 'Library/CloudStorage/OneDrive-个人/知识库'
    entries = list(kb_root.glob('**/dy-*.md'))

    # 排除 skill 设计方案目录
    entries = [e for e in entries if 'skill设计方案' not in str(e)]

    total = len(entries)
    print(f"📊 发现 {total} 个知识条目\n")

    success_count = 0
    fail_count = 0

    for idx, entry_path in enumerate(entries, 1):
        # 显示文件名
        filename = entry_path.stem
        print(f"[{idx}/{total}] {filename[:60]}...")

        # 增强条目
        if enhance_knowledge_entry(entry_path, analyzer):
            print(f"   ✅ 已优化")
            success_count += 1
        else:
            fail_count += 1

    print("\n" + "=" * 60)
    print("✅ 增强完成！")
    print("=" * 60)
    print(f"成功: {success_count} 个")
    print(f"失败: {fail_count} 个")
    print(f"总计: {total} 个")
    print("=" * 60)


if __name__ == '__main__':
    main()
