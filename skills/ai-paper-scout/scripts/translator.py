"""
翻译服务 - 支持多 provider 降级
"""
import os
import time
import subprocess
import json
from abc import ABC, abstractmethod


class TranslatorProvider(ABC):
    """翻译服务抽象基类"""

    @abstractmethod
    def translate(self, text: str) -> str:
        pass

    @abstractmethod
    def is_available(self) -> bool:
        pass


class LocalLLMTranslator(TranslatorProvider):
    """本地 LLM 翻译（使用配置的 API key）"""

    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')

    def is_available(self) -> bool:
        return bool(self.api_key) and self.api_key != "your-api-key-here"

    def translate(self, text: str) -> str:
        if not text or len(text.strip()) == 0:
            return text

        try:
            import anthropic

            client = anthropic.Anthropic(api_key=self.api_key)

            message = client.messages.create(
                model="claude-3-5-sonnet-20240620",
                max_tokens=4096,
                messages=[{
                    "role": "user",
                    "content": f"将以下英文翻译为简体中文，保持专业术语准确，只输出翻译结果：\n\n{text[:8000]}"
                }]
            )

            return message.content[0].text

        except Exception as e:
            raise Exception(f"翻译失败: {e}")


class AnthropicTranslator(TranslatorProvider):
    """Anthropic API 翻译"""

    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')

    def is_available(self) -> bool:
        return bool(self.api_key)

    def translate(self, text: str) -> str:
        if not text or len(text.strip()) == 0:
            return text

        import requests

        response = requests.post(
            'https://api.anthropic.com/v1/messages',
            headers={
                'x-api-key': self.api_key,
                'anthropic-version': '2023-06-01',
                'content-type': 'application/json'
            },
            json={
                'model': 'claude-3-5-haiku-20241022',
                'max_tokens': 4096,
                'messages': [{
                    'role': 'user',
                    'content': f'将以下英文翻译为简体中文，保持专业术语准确：\n\n{text[:8000]}'
                }]
            },
            timeout=90
        )

        if response.status_code == 200:
            return response.json()['content'][0]['text']
        else:
            raise Exception(f"API 返回 {response.status_code}")


class OpenAITranslator(TranslatorProvider):
    """OpenAI API 翻译（备用）"""

    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')

    def is_available(self) -> bool:
        return bool(self.api_key)

    def translate(self, text: str) -> str:
        if not text or len(text.strip()) == 0:
            return text

        import requests

        response = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            },
            json={
                'model': 'gpt-4o-mini',
                'messages': [{
                    'role': 'user',
                    'content': f'将以下英文翻译为简体中文：\n\n{text[:8000]}'
                }]
            },
            timeout=90
        )

        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content']
        else:
            raise Exception(f"API 返回 {response.status_code}")


class FallbackTranslator:
    """降级翻译器 - 尝试多个 provider"""

    def __init__(self, config=None):
        self.providers = []

        if config:
            # 优先使用配置中的 Anthropic key
            anthropic_key = config.get('anthropic_api_key')
            if anthropic_key and anthropic_key != "your-api-key-here":
                local = LocalLLMTranslator(anthropic_key)
                self.providers.append(('Anthropic', local))

            # 备用 OpenAI
            openai_key = config.get('openai_api_key')
            if openai_key and openai_key != "optional-api-key":
                openai = OpenAITranslator(openai_key)
                self.providers.append(('OpenAI', openai))

    def translate(self, text: str, max_retries=2) -> str:
        """尝试翻译，失败则降级到下一个 provider"""
        if not self.providers:
            print("  ⚠️  无可用翻译服务")
            return text

        for provider_name, provider in self.providers:
            for attempt in range(max_retries):
                try:
                    result = provider.translate(text)
                    return result
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(1)
                    else:
                        print(f"  ⚠️  {provider_name} 翻译失败: {e}")

        # 所有 provider 都失败，返回原文
        print("  ⚠️  所有翻译服务均失败，返回原文")
        return text

    def translate_long_text(self, text: str, chunk_size=6000) -> str:
        """分段翻译长文本"""
        if len(text) <= chunk_size:
            return self.translate(text)

        chunks = []
        total_chunks = (len(text) + chunk_size - 1) // chunk_size

        for i in range(0, len(text), chunk_size):
            chunk = text[i:i + chunk_size]
            chunk_num = i // chunk_size + 1
            print(f"  🌐 翻译片段 {chunk_num}/{total_chunks}...")
            translated = self.translate(chunk)
            chunks.append(translated)
            time.sleep(1)

        return '\n\n'.join(chunks)
