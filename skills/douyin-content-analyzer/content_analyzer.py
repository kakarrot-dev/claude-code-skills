#!/usr/bin/env python3
"""
AI 内容分析模块（优化版 v2.1）
- 改进的语义分句算法
- 简洁的概述生成（2-3 句话）
- 完整的知识点提取
- 准确的技巧总结
"""

import re
from typing import List, Dict, Tuple, Optional


class ContentAnalyzer:
    """智能内容分析器 v2.1"""

    def __init__(self):
        # 工具关键词
        self.tools = [
            'Stable Diffusion', 'SD', 'SDXL', 'Flux', 'Midjourney',
            'ComfyUI', 'Sora', 'Runway', 'Pika', 'LoRA', 'ControlNet',
            'Cinema Studio', 'Arri', 'Alexa', 'JSON'
        ]

        # 句子结束标记（用于智能分句）
        self.sentence_endings = [
            '所以', '因此', '总之', '记住', '最后',
            '首先', '第一', '第二', '第三',
            '那就是', '就是', '错', '对'
        ]

    def smart_split_sentences(self, text: str, max_sentences: int = 10) -> List[str]:
        """智能分句（处理无标点文本）

        Args:
            text: 原始文本
            max_sentences: 最多返回几句

        Returns:
            句子列表
        """
        sentences = []

        # 如果有标点，直接用标点分句
        if any(p in text for p in ['。', '！', '？']):
            sentences = re.split(r'[。！？]', text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
            return sentences[:max_sentences]

        # 无标点时，使用语义标记分句
        # 查找常见的句子边界词
        boundary_words = [
            '第一', '第二', '第三', '第四', '第五',
            '首先', '其次', '然后', '接着', '最后',
            '所以', '因此', '但是', '不过', '而且',
            '那就是', '就是说', '比如说'
        ]

        # 记录所有边界位置
        boundaries = [0]  # 开始位置

        for word in boundary_words:
            # 查找所有出现位置
            pos = 0
            while True:
                pos = text.find(word, pos)
                if pos == -1:
                    break
                # 确保前面有足够的内容
                if pos > 15 and pos not in boundaries:
                    boundaries.append(pos)
                pos += len(word)

        # 排序并去重
        boundaries = sorted(list(set(boundaries)))
        boundaries.append(len(text))  # 结束位置

        # 切分句子
        for i in range(len(boundaries) - 1):
            start = boundaries[i]
            end = boundaries[i + 1]
            sentence = text[start:end].strip()

            # 过滤太短的句子
            if len(sentence) > 15:
                sentences.append(sentence)

        # 如果分句太少，使用固定长度分割
        if len(sentences) < 3:
            chunk_size = len(text) // 5  # 分成5段
            sentences = []
            for i in range(0, len(text), chunk_size):
                chunk = text[i:i+chunk_size].strip()
                if len(chunk) > 20:
                    sentences.append(chunk)

        return sentences[:max_sentences]

    def extract_summary(self, text: str) -> str:
        """提取简洁概述（2-3 句话，50-100 字）

        Args:
            text: 转录文本

        Returns:
            简洁概述
        """
        # 获取前几句
        sentences = self.smart_split_sentences(text, max_sentences=5)

        # 生成概述：取前 2 句或前 100 字
        summary_parts = []
        total_length = 0

        for sentence in sentences[:3]:
            if total_length + len(sentence) > 100:
                # 如果超过 100 字，截断并结束
                remaining = 100 - total_length
                if remaining > 20:
                    summary_parts.append(sentence[:remaining] + '...')
                break
            else:
                summary_parts.append(sentence)
                total_length += len(sentence)

            # 至少 2 句话
            if len(summary_parts) >= 2 and total_length > 50:
                break

        # 拼接概述
        summary = '。'.join(summary_parts)
        if not summary.endswith('。') and not summary.endswith('...'):
            summary += '。'

        return summary

    def extract_key_points(self, text: str) -> List[str]:
        """提取核心知识点（3-5 个完整要点）

        Args:
            text: 转录文本

        Returns:
            知识点列表
        """
        points = []

        # 方法1: 查找明确的列举（第一、第二、第三）
        numbered_keywords = ['第一', '第二', '第三', '第四', '第五']

        for keyword in numbered_keywords:
            if keyword in text:
                # 找到关键词的位置
                start_pos = text.find(keyword)

                # 查找下一个编号或结束位置
                end_pos = len(text)
                for next_kw in numbered_keywords:
                    if next_kw == keyword:
                        continue
                    next_pos = text.find(next_kw, start_pos + len(keyword))
                    if next_pos != -1 and next_pos < end_pos:
                        end_pos = next_pos

                # 提取这一段完整内容
                point_text = text[start_pos:end_pos].strip()

                # 限制长度（避免太长）
                if len(point_text) > 80:
                    point_text = point_text[:80] + '...'

                if point_text and point_text not in points:
                    points.append(point_text)

        # 方法2: 如果没有明确列举，提取包含核心概念的句子
        if len(points) < 3:
            sentences = self.smart_split_sentences(text, max_sentences=10)

            # 核心关键词
            core_keywords = [
                '技巧', '方法', '步骤', '要点', '关键',
                '控制', '提示词', '参数', '光线', '画面',
                '真实', '效果', '风格', '模型', '工作流'
            ]

            for sentence in sentences:
                # 检查是否包含核心关键词
                if any(kw in sentence for kw in core_keywords):
                    # 限制长度
                    if len(sentence) > 80:
                        sentence = sentence[:80] + '...'

                    if sentence not in points:
                        points.append(sentence)

                if len(points) >= 5:
                    break

        # 返回 3-5 个要点
        return points[:5] if points else ['详见原始转录文本']

    def extract_techniques(self, text: str) -> List[str]:
        """提取实用技巧（完整的指导性语句）

        Args:
            text: 转录文本

        Returns:
            技巧列表
        """
        techniques = []

        # 查找"你要/需要/可以/应该"开头的完整指导
        instruction_starters = ['你要', '需要', '可以', '应该', '必须', '记住', '告诉']

        for starter in instruction_starters:
            # 找到所有出现位置
            pos = 0
            while True:
                pos = text.find(starter, pos)
                if pos == -1:
                    break

                # 提取后面的内容（到下一个指导词或句子结束）
                end_pos = pos + len(starter) + 50  # 先取50个字符

                # 查找合适的结束位置
                for end_marker in ['第一', '第二', '所以', '因此', '但是', '而且']:
                    marker_pos = text.find(end_marker, pos + len(starter))
                    if marker_pos != -1 and marker_pos < end_pos:
                        end_pos = marker_pos

                # 确保不超过100字符
                if end_pos > pos + len(starter) + 100:
                    end_pos = pos + len(starter) + 100

                technique = text[pos:end_pos].strip()

                # 清理技巧文本
                if len(technique) > 15 and technique not in techniques:
                    # 移除开头的指示词，只保留动作部分
                    for s in instruction_starters:
                        if technique.startswith(s):
                            technique = technique[len(s):].strip()
                            break

                    if technique:
                        techniques.append(technique)

                pos += len(starter)

                if len(techniques) >= 5:
                    break

            if len(techniques) >= 5:
                break

        # 返回最多5个技巧
        return techniques[:5] if techniques else ['详见原始转录文本']

    def extract_tools_and_params(self, text: str) -> Tuple[List[str], Dict[str, str]]:
        """提取工具和参数

        Args:
            text: 转录文本

        Returns:
            (工具列表, 参数字典)
        """
        found_tools = []
        params = {}

        # 提取工具（大小写不敏感）
        text_lower = text.lower()
        for tool in self.tools:
            if tool.lower() in text_lower:
                # 避免重复
                if tool not in found_tools:
                    found_tools.append(tool)

        # 提取参数
        param_patterns = [
            (r'CFG[^0-9]*([0-9.]+)', 'CFG Scale'),
            (r'步数[^0-9]*([0-9]+)', 'Steps'),
            (r'权重[^0-9]*([0-9.]+)', 'Weight'),
        ]

        for pattern, param_name in param_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                params[param_name] = str(matches[0])

        return found_tools, params

    def analyze(self, text: str) -> Dict:
        """完整分析文本

        Args:
            text: 转录文本

        Returns:
            分析结果字典
        """
        summary = self.extract_summary(text)
        key_points = self.extract_key_points(text)
        techniques = self.extract_techniques(text)
        tools, params = self.extract_tools_and_params(text)

        return {
            'summary': summary,
            'key_points': key_points,
            'techniques': techniques,
            'tools': tools,
            'params': params
        }


def main():
    """测试内容分析"""
    analyzer = ContentAnalyzer()

    # 测试文本（无标点）
    test_text = """
    我发现很多人对 Jason 提示词有一个很大的误区那就是以为只要把提示词写成 Jason 格式画面就一定会变好看错Jason 本身并不负责审美他真正解决的问题只有一个那就是让结果变得更可靠今天三个角度只要你了解并掌握 Jason 提示词首先 Jason 只是一个结构化指令它并不能让你的画面更艺术只能让输出更干净所以我们在使用 Jason 的时候一定要明确结构框架正确的写法是主体加环境加风格这样第一行一定是 Subject它是整张图的锚点后面才是环境和风格如果你一上来就写风格应该很容易直接带著风格乱跑第二 Jason 解决的是规划而不是创意很多人画面不好看是你本身的审美描述就有问题Jason 只能帮你减少随机性所以用 Jason 有一个必要前提就是你必须先有好的创意参考第三 Jason 并不是在所有工具里都好用比如在某些工具中Jason 几乎没有意义因为他主要识别的仍然是自然语言
    """

    result = analyzer.analyze(test_text)

    print("=" * 60)
    print("📝 内容概述:")
    print(f"   长度: {len(result['summary'])} 字")
    print(f"   {result['summary']}")

    print("\n📌 核心知识点:")
    for i, point in enumerate(result['key_points'], 1):
        print(f"   {i}. {point}")

    print("\n🎯 实用技巧:")
    for i, tech in enumerate(result['techniques'], 1):
        print(f"   {i}. {tech}")

    print("\n🛠️ 工具:")
    print(f"   {result['tools']}")

    print("\n⚙️ 参数:")
    print(f"   {result['params']}")
    print("=" * 60)


if __name__ == '__main__':
    main()
