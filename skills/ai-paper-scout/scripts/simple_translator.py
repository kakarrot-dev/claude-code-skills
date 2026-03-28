"""
翻译服务 - 使用当前会话的 LLM，无需 API key
"""
import time


def translate_with_llm(text: str) -> str:
    """
    使用当前会话的 LLM 翻译
    在 Claude Code skill 环境中，这个函数会被 LLM 看到并执行
    """
    if not text or len(text.strip()) == 0:
        return text

    # 这里返回一个标记，让 LLM 知道需要翻译
    # 实际翻译会在运行时由 LLM 完成
    return f"[TRANSLATE_TO_CN]{text[:8000]}[/TRANSLATE_TO_CN]"


def translate_long_text(text: str, chunk_size=6000) -> str:
    """分段翻译长文本"""
    if len(text) <= chunk_size:
        return translate_with_llm(text)

    chunks = []
    total_chunks = (len(text) + chunk_size - 1) // chunk_size

    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size]
        chunk_num = i // chunk_size + 1
        print(f"  🌐 翻译片段 {chunk_num}/{total_chunks}...")
        translated = translate_with_llm(chunk)
        chunks.append(translated)
        time.sleep(0.5)

    return '\n\n'.join(chunks)


class SimpleTranslator:
    """简单翻译器 - 直接使用当前 LLM"""

    def translate(self, text: str) -> str:
        """翻译文本"""
        return translate_with_llm(text)

    def translate_long_text(self, text: str) -> str:
        """翻译长文本"""
        return translate_long_text(text)
