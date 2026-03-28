import json
import os
from pathlib import Path

def load_config():
    """加载配置，优先使用 config.json，fallback 到环境变量"""
    config_path = Path(__file__).parent.parent / "config.json"

    if config_path.exists():
        with open(config_path) as f:
            return json.load(f)

    # Fallback 到环境变量
    return {
        "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY"),
        "semantic_scholar_api_key": os.getenv("SEMANTIC_SCHOLAR_API_KEY"),
        "github_token": os.getenv("GITHUB_TOKEN"),
        "default_project": "boss-agi",
        "search_settings": {
            "max_results": 10,
            "months_back": 6,
            "min_score": 60
        }
    }

def validate_config(config):
    """验证必需配置"""
    if not config.get("anthropic_api_key"):
        raise ValueError("缺少 ANTHROPIC_API_KEY，请配置 config.json 或环境变量")
    return True
