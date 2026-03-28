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

**在 Claude Code 中运行时无需配置**，会自动使用内置 API。

如需自定义配置，复制配置模板：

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

### 自动提取关键词

```bash
python scripts/main.py --keywords auto --project boss-agi
```

### 周报模式

```bash
python scripts/main.py --keywords auto --project boss-agi --weekly-digest
```

### 参数说明

- `--keywords`: 搜索关键词（必需），或 `auto` 自动提取
- `--project`: 项目名称（默认 boss-agi）
- `--max-results`: 每个平台最大结果数（默认 10）
- `--weekly-digest`: 生成周报文件
- `--min-score`: 最低分数阈值（默认 60）

## 输出

文档保存到 `output/{project}/papers/`：

- `{arxiv_id}-en.md` - 英文版
- `{arxiv_id}-cn.md` - 中文版
- `digest-{date}.md` - 周报（使用 --weekly-digest）

## 评分标准

**4 维度打分（总分 100）**：
- 相关性（0-40分）：LLM 评估与项目的相关度
- 代码实现（0-30分）：是否有 GitHub 代码仓库
- 学术质量（0-20分）：基于引用数
- 时效性（0-10分）：发布时间越近分数越高

默认过滤阈值：60 分

## 定期推送

参考 `docs/scheduling-guide.md` 配置系统定时任务（cron/systemd/launchd）。

## 成本估算

单次搜索约 $0.10-0.30（取决于论文数量和摘要长度）。

## 限制

- arXiv API 限流：3秒/次
- Semantic Scholar 无需 API Key，但有速率限制
- 仅支持最近 6 个月的论文
