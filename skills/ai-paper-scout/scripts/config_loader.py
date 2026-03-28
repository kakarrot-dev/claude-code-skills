import json
import os
from pathlib import Path

def load_config():
    """加载配置，优先使用环境变量，最后 fallback 到 config.json"""
    # 优先使用环境变量（Claude Code 会自动设置）
    config = {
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

    # Fallback 到 config.json
    config_path = Path(__file__).parent.parent / "config.json"
    if config_path.exists():
        file_config = json.load(open(config_path))
        # 只覆盖未设置的值
        if not config["anthropic_api_key"]:
            config["anthropic_api_key"] = file_config.get("anthropic_api_key")
        if not config["semantic_scholar_api_key"]:
            config["semantic_scholar_api_key"] = file_config.get("semantic_scholar_api_key")
        if not config["github_token"]:
            config["github_token"] = file_config.get("github_token")

    return config

def validate_config(config):
    """验证必需配置"""
    if not config.get("anthropic_api_key"):
        raise ValueError("缺少 ANTHROPIC_API_KEY，请确保在 Claude Code 环境中运行")
    return True
