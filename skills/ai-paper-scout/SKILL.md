---
name: ai-paper-scout
description: 搜索前沿 AI 论文并翻译为简体中文，双语双文档存储到项目目录
---

# AI Paper Scout

搜索 arXiv 和 Semantic Scholar 上的前沿 AI 论文，使用 LLM 智能打分，翻译为简体中文，生成双语 Markdown 文档。

## 安装

```bash
cd skills/ai-paper-scout
pip install -r requirements.txt
```

## 配置

复制配置模板：

```bash
cp config.example.json config.json
```

编辑 `config.json`：

```json
{
  "anthropic_api_key": "your-api-key-here",
  "semantic_scholar_api_key": "optional",
  "github_token": "optional",
  "default_project": "boss-agi",
  "search_settings": {
    "max_results": 10,
    "months_back": 6,
    "min_score": 60
  }
}
```

或使用环境变量：

```bash
export ANTHROPIC_API_KEY=your-key
```

## 使用

### 基础搜索

```bash
python scripts/main.py --keywords "multimodal reasoning" --project boss-agi
```

### 参数说明

- `--keywords`: 搜索关键词（必需）
- `--project`: 项目名称（默认 boss-agi）
- `--max-results`: 每个平台最大结果数（默认 10）

## 输出

文档保存到 `output/{project}/papers/`：

- `{arxiv_id}-en.md` - 英文版
- `{arxiv_id}-cn.md` - 中文版

## 评分标准

**相关性（0-40分）**：
- 40分：核心技术直接相关
- 30分：相关领域重要进展
- 20分：边缘相关
- 10分：弱相关

低于 20 分的论文会被过滤。

## 成本估算

单次搜索约 $0.10-0.30（取决于论文数量和摘要长度）。

## 限制

- arXiv API 限流：3秒/次
- Semantic Scholar 无需 API Key，但有速率限制
- 仅支持最近 6 个月的论文
