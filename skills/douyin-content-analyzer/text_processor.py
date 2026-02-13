#!/usr/bin/env python3
"""
文本处理模块
- 简繁转换（繁体 → 简体）
- 标点符号恢复（使用规则和模式）
"""

import re
from typing import Optional


class TextProcessor:
    """文本处理器 - 简繁转换和标点恢复"""

    def __init__(self):
        # 简繁转换映射表（常用字）
        self.tradition_to_simplified = {
            '圖': '图', '為': '为', '時': '时', '個': '个', '會': '会',
            '來': '来', '說': '说', '過': '过', '還': '还', '這': '这',
            '們': '们', '對': '对', '開': '开', '關': '关', '於': '于',
            '從': '从', '後': '后', '與': '与', '給': '给', '發': '发',
            '動': '动', '經': '经', '現': '现', '當': '当', '將': '将',
            '樣': '样', '種': '种', '應': '应', '點': '点', '讓': '让',
            '幾': '几', '處': '处', '見': '见', '間': '间', '兩': '两',
            '並': '并', '產': '产', '實': '实', '無': '无', '電': '电',
            '話': '话', '議': '议', '變': '变', '體': '体', '難': '难',
            '學': '学', '術': '术', '業': '业', '機': '机', '環': '环',
            '畫': '画', '視': '视', '覺': '觉', '質': '质', '線': '线',
            '層': '层', '態': '态', '緒': '绪', '濃': '浓', '識': '识',
            '認': '认', '錯': '错', '鏡': '镜', '頭': '头', '語': '语',
            '詞': '词', '參': '参', '數': '数', '權': '权', '重': '重',
            '覽': '览', '訓': '训', '嘛': '嘛', '斷': '断', '虛': '虚',
            '化': '化', '氣': '气', '彩': '彩', '調': '调', '構': '构',
            '籍': '籍', '抽': '抽', '卡': '卡', '隨': '随', '機': '机',
            '拼': '拼', '呈': '呈', '比': '比', '例': '例', '整': '整',
            '騙': '骗', '派': '派', '臺': '台', '攝': '摄', '選': '选',
            '擇': '择', '班': '班', '反': '反', '射': '射', '決': '决',
            '虛': '虚', '糊': '糊', '屬': '属', '剛': '刚', '膠': '胶',
            '帶': '带', '沒': '没', '價': '价', '值': '值', '塌': '塌',
            '陷': '陷', '操': '操', '控': '控', '默': '默', '穿': '穿',
            '透': '透', '閃': '闪', '單': '单', '純': '纯', '碎': '碎',
            '輯': '辑', '邏': '逻', '輯': '辑', '導': '导', '則': '则',
            '復': '复', '雜': '杂', '強': '强', '須': '须', '條': '条',
            '項': '项', '設': '设', '計': '计', '結': '结', '構': '构',
            '確': '确', '標': '标', '準': '准', '規': '规', '則': '则',
        }

        # 标点恢复的规则模式
        self.punctuation_patterns = [
            # 句子结束标记
            (r'(所以|因此|总之|记住|最后)([^，。！？]{10,})', r'\1，\2'),
            # 列举标记
            (r'(第[一二三四五])([^，。！？]{5,})', r'\1，\2'),
            (r'([一二三四五六七八九十]+是)([^，。！？]{5,})', r'\1，\2'),
            # 转折连接
            (r'(但是|不过|然而)([^，。！？]{5,})', r'\1，\2'),
            # 因果关系
            (r'(因为)([^，。！？]{10,})', r'\1\2，'),
        ]

    def convert_to_simplified(self, text: str) -> str:
        """繁体转简体

        Args:
            text: 繁体文本

        Returns:
            简体文本
        """
        # 尝试使用 opencc（如果安装了）
        try:
            import opencc
            converter = opencc.OpenCC('t2s')  # 不需要 .json 后缀
            return converter.convert(text)
        except (ImportError, Exception) as e:
            # 如果没有 opencc 或出错，使用内置映射表
            result = text
            for trad, simp in self.tradition_to_simplified.items():
                result = result.replace(trad, simp)
            return result

    def restore_punctuation(self, text: str) -> str:
        """恢复标点符号（基础版本）

        Args:
            text: 无标点文本

        Returns:
            添加了基础标点的文本
        """
        result = text

        # 应用标点规则
        for pattern, replacement in self.punctuation_patterns:
            result = re.sub(pattern, replacement, result)

        # 在常见的句子结束词后添加句号
        end_words = ['真实', '出来', '画面', '效果', '方法', '技巧', '试试']
        for word in end_words:
            # 如果词后面跟着中文且距离较远，添加句号
            result = re.sub(f'({word})([^，。！？]{{20,}})', r'\1。\2', result)

        return result

    def process(self, text: str, convert_simplified: bool = True,
                restore_punct: bool = True) -> str:
        """完整文本处理流程

        Args:
            text: 原始文本
            convert_simplified: 是否转简体
            restore_punct: 是否恢复标点

        Returns:
            处理后的文本
        """
        result = text

        if convert_simplified:
            result = self.convert_to_simplified(result)

        if restore_punct:
            result = self.restore_punctuation(result)

        return result


def main():
    """测试文本处理"""
    processor = TextProcessor()

    # 测试繁简转换
    test_text = "你的AI圖之所以講是因為你不會控制光線"
    print("原文:", test_text)
    print("简体:", processor.convert_to_simplified(test_text))

    # 测试标点恢复
    test_text2 = "第一要控制体积光第二要控制反光第三要控制布光层次"
    print("\n原文:", test_text2)
    print("加标点:", processor.restore_punctuation(test_text2))


if __name__ == '__main__':
    main()
