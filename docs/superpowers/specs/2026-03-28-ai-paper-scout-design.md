# AI Paper Scout - 设计文档

## 概述

AI Paper Scout 是一个通用的 AI 论文搜索与推荐 skill，能够：
- 从权威平台（arXiv、Semantic Scholar）搜索前沿论文
- 通过 GitHub Search API 查找论文的开源代码实现
- 基于目标项目的技术栈智能打分和筛选
- 自动翻译为中英双语 Markdown 文档
- 支持主动查询和定期推送两种模式

**核心特性**：
- 通用化设计：支持任意项目，通过配置指定项目路径
- 智能筛选：LLM 综合评估论文的相关性、代码实现、学术质量、时效性
- 双语输出：英文原文 + 中文翻译，保留图片 URL
- 可落地性：优先推荐有开源代码实现的论文

## 使用场景

**场景 1：为特定项目寻找技术灵感**
```
用户："为 /path/to/boss-agi 找一下 Multi-Agent 协作的最新论文"
↓
Skill 分析 boss-agi 技术栈 → 搜索相关论文 → 打分筛选 → 生成双语文档
```

**场景 2：定期技术追踪**
```
配置每周推送 → 自动搜索 → 筛选高分论文 → 推送摘要 + 保存文档
```

**场景 3：临时查询**
```
用户："找一下 RAG 优化的最新论文"
↓
直接搜索（不依赖项目上下文）→ 返回结果
```

## 整体架构

### 目录结构

```
skills/ai-paper-scout/
├── SKILL.md                    # 主入口（用户手册）
├── config.json                 # 配置文件（项目路径、API Key、推送设置）
├── scripts/
│   ├── search_papers.py        # 多平台 API 聚合
│   ├── score_papers.py         # LLM 打分逻辑
│   ├── translate_paper.py      # 翻译引擎
│   └── extract_keywords.py     # 从项目代码提取技术关键词
├── memory/
│   ├── projects/               # 按项目存储
│   │   └── {project_name}/
│   │       ├── keywords.json   # 技术关键词缓存
│   │       └── recommended.json # 已推荐论文记录
│   └── cache/
│       └── api_cache.json      # API 响应缓存（24小时）
└── output/
    └── {project_name}/         # 按项目输出
        └── papers/
            ├── YYYY-MM-DD-{title}-en.md
            └── YYYY-MM-DD-{title}-zh.md
```

### 配置文件管理

**配置文件结构**：
- `config.example.json` - 模板文件（提交到 git）
- `config.json` - 实际配置（包含 API Key，不提交）
- `.gitignore` 中添加 `config.json`

**config.example.json 示例**：

```json
{
  "projects": {
    "boss-agi": {
      "path": "/Users/kakarrot/Developer/boss-agi",
      "enabled": true,
      "keywords": ["multi-agent", "memory system", "tool calling"],
      "schedule": {
        "enabled": false,
        "min_score": 70
      }
    }
  },
  "api_keys": {
    "semantic_scholar": "YOUR_API_KEY_HERE",
    "anthropic": "YOUR_API_KEY_HERE",
    "github": "YOUR_GITHUB_TOKEN_HERE"
  },
  "search": {
    "max_results": 20,
    "time_range_months": 6,
    "min_citations": 5
  },
  "scoring": {
    "model": "claude-sonnet"
  },
  "translation": {
    "model": "claude-haiku",
    "preserve_terms": ["Transformer", "BERT", "GPT"]
  }
}
```

**首次使用**：
```bash
cp config.example.json config.json
# 编辑 config.json 填入真实 API Key
```

## 核心流程

### 流程图

```
用户触发（主动查询 / 定期推送）
    ↓
解析意图（提取关键词 + 项目路径）
    ↓
[是否指定项目?]
    ├─ 是 → 提取项目技术关键词（缓存 7 天）
    └─ 否 → 使用用户提供的关键词
    ↓
多平台并行搜索
    ├─ arXiv API
    └─ Semantic Scholar API
    ↓
合并去重（基于 arXiv ID / DOI / 标题）
    ↓
GitHub Search API 查找代码仓库（基于论文标题）
    ↓
LLM 打分筛选（相关性 + 代码 + 学术 + 时效）
    ↓
过滤低分论文（< 60 分）
    ↓
提取论文详情（PDF、图片 URL、代码仓库）
    ↓
翻译（英 → 中，保留专有名词）
    ↓
生成双语 Markdown 文档
    ↓
保存到 output/{project_name}/papers/
    ↓
更新推荐缓存（避免重复推荐）
    ↓
返回结果（对话 / 推送消息）
```

### 关键步骤详解

#### 1. 项目关键词提取

**输入**：项目路径（如 `/Users/kakarrot/Developer/boss-agi`）

**处理逻辑**：
1. 读取 `README.md`、`CLAUDE.md`、`package.json`/`pyproject.toml`
2. 使用 LLM 提取技术关键词
3. 缓存到 `memory/projects/{project_name}/keywords.json`（7 天有效）

**LLM Prompt**：
```
分析以下项目文档，提取 5-10 个核心技术关键词（英文）：

项目描述：{readme_content}
技术栈：{tech_stack}

要求：
- 关键词必须是技术术语（如 multi-agent、RAG、vector database）
- 优先提取 AI/ML 相关技术
- 返回 JSON 数组格式

示例输出：["multi-agent", "memory system", "tool calling"]
```

**输出**：`["multi-agent", "memory system", "tool calling", "context management"]`


#### 2. 多平台论文搜索

**arXiv API**：
- 端点：`http://export.arxiv.org/api/query`
- 查询示例：`search_query=cat:cs.AI+AND+all:multi-agent&sortBy=submittedDate&sortOrder=descending`
- 限流：3 秒/次
- 返回字段：标题、摘要、作者、PDF 链接、发表时间、arXiv ID

**Semantic Scholar API**：
- 端点：`https://api.semanticscholar.org/graph/v1/paper/search`
- 查询示例：`query=multi-agent&fields=title,abstract,authors,citationCount,influentialCitationCount,year`
- 限流：100 次/5 分钟
- 返回字段：引用数、影响力分数、作者机构、相关论文

**Papers with Code 集成**：
- **API 状态**：原 API (`paperswithcode.com/api/v1`) 已重定向到 Hugging Face，不可用
- **备选方案**：通过论文标题在 GitHub 搜索代码仓库
  - 使用 GitHub Search API：`https://api.github.com/search/repositories?q={paper_title}+in:readme`
  - 筛选条件：Star > 50，README 中包含论文标题
  - 限流：5000 次/小时（需 GitHub Token）

**去重逻辑**：
1. 优先使用 arXiv ID 匹配
2. 其次使用 DOI 匹配
3. 最后使用标题相似度（Levenshtein 距离 > 0.9）


#### 3. LLM 打分与筛选

**打分维度**（总分 100）：

| 维度 | 权重 | 评分标准 |
|------|------|---------|
| 技术相关性 | 40% | LLM 判断论文与项目技术栈的匹配度（0-40分） |
| 代码实现 | 30% | 有 GitHub +15分，Star>100 额外+10分，Star>500 额外+5分（最高 30 分） |
| 学术质量 | 20% | 顶会/顶刊 +10分，引用>50 额外+5分，引用>100 额外+5分（最高 20 分） |
| 时效性 | 10% | 3个月内 +10分，6个月内 +5分，1年内 +2分 |

**LLM 打分 Prompt**：
```
你是 AI 技术专家。目标项目技术栈：
{project_keywords}

评估以下论文与项目的相关性（0-40分）：
- 标题：{title}
- 摘要：{abstract}

评分标准：
- 35-40分：核心技术直接相关，可立即应用
- 25-34分：相关领域，有借鉴价值
- 15-24分：间接相关，可作参考
- 0-14分：关联度低

只返回分数和一句话理由（结合项目需求和技术实现）。
格式：{"score": 35, "reason": "该论文的多 Agent 协作框架与项目的 Agent 调度逻辑高度相关"}
```

**错误处理**：
- 如果 LLM 返回格式不符（非 JSON 或缺少字段），使用正则提取分数：
  - 正则规则：`\b([0-3]?[0-9]|40)\b`（匹配 0-40 之间的整数）
  - 取第一个匹配的数字作为分数
- 如果无法提取分数，默认给 20 分（中等相关性）
- 记录格式错误日志，便于后续优化 Prompt

**筛选阈值**：
- 总分 ≥ 70 分：强推荐（定期推送）
- 总分 60-69 分：推荐（主动查询返回）
- 总分 < 60 分：过滤


#### 4. 翻译与文档生成

**翻译策略**：

1. **翻译内容**：
   - 标题、摘要、关键发现、方法概述、结论
   - 不翻译：作者名、机构名、专有名词（Transformer、BERT 等）

2. **图片处理**：
   - 优先从 arXiv HTML 版本提取图片 URL（格式：`https://arxiv.org/html/{arxiv_id}/extracted/{figure}.png`）
   - **Fallback 方案**：
     1. 如果论文无 HTML 版本，使用 PyMuPDF 从 PDF 提取图片
     2. 如果 PDF 提取失败，尝试从 Semantic Scholar 获取预览图
     3. 如果都失败，标注"该论文暂无图片，请查看原文"
   - 保留原始 URL，不下载到本地
   - Markdown 中用 `![Figure 1](url)` 引用

3. **翻译 Prompt**：
```
将以下学术论文内容翻译为自然流畅的简体中文：

{content}

要求：
- 保持专业术语准确性
- 保留专有名词的英文（如 Transformer、BERT、GPT）
- 保留作者名和机构名
- 使用学术风格，避免口语化
- 不要添加额外解释

只返回翻译后的文本。
```


**Markdown 文档模板**：

```markdown
---
title: {中文标题}
title_en: {英文标题}
arxiv_id: {arXiv ID}
authors: {作者列表}
published: {发表时间}
score: {综合得分}
github: {代码仓库链接}
citations: {引用数}
project: {关联项目名称}
---

# {标题}

## 基本信息
- **arXiv ID**: {arxiv_id}
- **作者**: {authors}
- **发表时间**: {published}
- **引用数**: {citations}
- **代码**: [{github_repo}]({github_url}) ⭐ {stars}
- **综合得分**: {score}/100

## 摘要
{翻译后的摘要}

## 关键发现
{翻译后的关键点，3-5 条}

## 方法概述
{翻译后的方法描述}

## 图表
![Figure 1]({image_url_1})
*图1：{图片说明}*

![Figure 2]({image_url_2})
*图2：{图片说明}*

## 为什么推荐给 {project_name}

**技术相关性**（{relevance_score}/40）：
{LLM 生成的相关性分析，结合项目需求和技术实现}

**可落地性**：
- 代码实现：{github_url}
- 技术栈：{tech_stack}
- 应用场景：{use_cases}

**潜在价值**：
{如何应用到项目中，具体改进点}

## 原文链接
- PDF: {pdf_url}
- arXiv: {arxiv_url}
- Semantic Scholar: {s2_url}
- Papers with Code: {pwc_url}
```


## 触发方式与交互

### 1. 主动查询模式

**触发词**：
- "找一下 {领域} 的最新论文"
- "为 {项目} 推荐 {技术} 相关的论文"
- "搜索 {主题} 的研究"

**交互示例**：
```
用户："为 boss-agi 找一下 Multi-Agent 协作的最新论文"
↓
AI：正在分析 boss-agi 技术栈...
    已提取关键词：multi-agent, memory system, tool calling
    正在搜索 arXiv、Semantic Scholar、Papers with Code...
↓
AI：找到 5 篇相关论文（总分 ≥ 60）：

1. [85分] AutoGen: Enabling Next-Gen LLM Applications
   - 推荐理由：与 boss-agi 的多 Agent 架构高度相关，可优化 Agent 调度逻辑
   - 代码：github.com/microsoft/autogen ⭐ 15k
   - 已保存：output/boss-agi/papers/2026-03-28-autogen-zh.md

2. [78分] MetaGPT: Meta Programming for Multi-Agent...
   ...

查看详情请打开对应的 Markdown 文件。
```


### 2. 定期推送模式

**实现方式**：
定期推送需要外部调度器，Claude Code Skills 本身不支持 cron。

**推荐方案**：使用系统 cron（跨平台，配置简单）

Skill 本身只提供配置示例文档，不实现调度器配置生成脚本。用户需手动配置 cron/systemd/launchd。

**系统 cron 配置示例**：
   ```bash
   # 编辑 crontab
   crontab -e

   # 添加任务（每周一 9:00）
   0 9 * * 1 cd /path/to/skillsets && /ai-paper-scout --project boss-agi
   ```

2. **systemd timer（Linux）**：
   创建 `~/.config/systemd/user/ai-paper-scout.timer`

3. **launchd（macOS）**：
   创建 `~/Library/LaunchAgents/com.user.ai-paper-scout.plist`

4. **手动触发**：
   用户定期运行 `/ai-paper-scout --weekly-digest`

**配置方式**：
在 `config.json` 中配置项目的推送计划：
```json
{
  "projects": {
    "boss-agi": {
      "schedule": {
        "enabled": true,
        "min_score": 70
      }
    }
  }
}
```

**推送逻辑**：
1. 定时触发（如每周一 9:00）
2. 基于项目关键词搜索
3. 筛选本周新增的高分论文（≥ 70分）
4. 生成推送消息

**推送消息格式**：
```
📚 本周 AI 前沿论文推荐（boss-agi）

找到 3 篇高分论文：

1. [85分] AutoGen: 多 Agent 协作框架
   🔗 与项目的关联：可优化当前的 Agent 调度逻辑
   📄 已保存：output/boss-agi/papers/2026-03-28-autogen-zh.md

2. [78分] MemGPT: 虚拟上下文管理
   🔗 与项目的关联：可改进记忆系统的长期存储策略
   📄 已保存：output/boss-agi/papers/2026-03-28-memgpt-zh.md

3. [72分] ToolLLM: 工具学习框架
   🔗 与项目的关联：可增强技能系统的工具调用能力
   📄 已保存：output/boss-agi/papers/2026-03-28-toolllm-zh.md
```


## 错误处理与边界

### 异常场景处理

| 场景 | 处理方式 |
|------|---------|
| API 限流（429） | 指数退避重试（1s, 2s, 4s），3次后跳过该平台 |
| 网络超时 | 单个请求超时 10s，失败后记录日志继续 |
| 翻译失败 | 保留英文原文，标注"翻译失败，请查看原文" |
| 无搜索结果 | 提示："未找到相关论文，可以尝试更具体的关键词" |
| PDF 无法访问 | 跳过图片提取，仅保存文本内容 |
| 论文无 GitHub 仓库 | 代码实现维度得 0 分，标注"该论文暂无开源代码" |
| 关键词提取失败 | 使用预设关键词列表（Multi-Agent、Memory、Tool Calling） |
| 缓存文件损坏 | 重建缓存，记录警告日志 |
| 项目路径不存在 | 提示用户检查路径，或使用临时关键词搜索 |

### 性能约束

- 单次搜索最多返回 20 篇候选论文
- LLM 打分批量处理（5篇/批），避免过多 API 调用
- 翻译使用 Claude Haiku（成本低），打分使用 Sonnet（质量高）
- 本地缓存 30 天内推荐过的论文，避免重复
- API 响应缓存 24 小时（减少重复请求）


### 数据隐私与安全

- API Key 存储在 `config.json`，不提交到 git
- 论文缓存文件不包含敏感信息，可以提交
- 用户可配置是否保存搜索历史

## 技术实现细节

### 依赖库

```python
# 核心依赖
requests          # HTTP 请求
feedparser        # arXiv RSS 解析
anthropic         # Claude API（翻译和打分）
python-dateutil   # 日期处理
Levenshtein       # 标题去重
PyMuPDF           # PDF 图片提取（arXiv HTML 不可用时的 fallback）
```

### 关键函数签名

```python
# scripts/extract_keywords.py
def extract_project_keywords(project_path: str) -> list[str]:
    """从项目代码提取技术关键词"""
    pass

# scripts/search_papers.py
def search_arxiv(keywords: list[str], months: int = 6) -> list[dict]:
    """搜索 arXiv 论文"""
    pass

def search_semantic_scholar(keywords: list[str]) -> list[dict]:
    """搜索 Semantic Scholar"""
    pass

def search_papers_with_code(keywords: list[str]) -> list[dict]:
    """搜索 Papers with Code"""
    pass

def deduplicate_papers(papers: list[dict]) -> list[dict]:
    """去重论文列表"""
    pass

# scripts/score_papers.py
def score_paper(paper: dict, project_keywords: list[str]) -> dict:
    """LLM 打分单篇论文"""
    pass

def batch_score_papers(papers: list[dict], project_keywords: list[str]) -> list[dict]:
    """批量打分"""
    pass

# scripts/translate_paper.py
def translate_content(content: str, preserve_terms: list[str]) -> str:
    """翻译论文内容"""
    pass

def generate_markdown(paper: dict, project_name: str) -> tuple[str, str]:
    """生成英文和中文 Markdown 文档"""
    pass
```


## 实现优先级

### Phase 1：核心搜索功能（MVP）
- [ ] 实现 arXiv API 搜索
- [ ] 实现 Semantic Scholar API 搜索
- [ ] 基础去重逻辑
- [ ] LLM 打分（仅相关性维度）
- [ ] 基础翻译功能（生成中英双语 Markdown）

### Phase 2：完整打分与代码集成
- [ ] 实现 GitHub Search API 集成（查找论文代码仓库）
- [ ] 完整打分逻辑（4 个维度）
- [ ] 图片 URL 提取

### Phase 3：项目集成
- [ ] 项目关键词自动提取
- [ ] 配置文件管理
- [ ] 推荐缓存机制
- [ ] "为什么推荐"生成逻辑

### Phase 4：定期推送
- [ ] 定时任务调度
- [ ] 推送消息格式化
- [ ] 多项目支持

## 成本估算

**单次搜索成本**（假设找到 10 篇论文）：
- 关键词提取：1 次 LLM 调用（Sonnet）≈ $0.01
- 打分：10 次 LLM 调用（Sonnet）≈ $0.10
- 翻译：10 篇论文（Haiku）≈ $0.20
- **总计**：≈ $0.31/次

**月度成本估算**（1 个项目，每周推送）：
- 4 次推送 × $0.31 = $1.24/月


## 未来扩展

### 可选功能
- 支持更多数据源（Google Scholar、ACL Anthology）
- 论文摘要生成（用 LLM 生成更简洁的摘要）
- 相关论文推荐（基于引用关系）
- 论文对比功能（对比多篇论文的方法和结果）
- 自定义打分权重（用户可调整 4 个维度的权重）

### 集成可能性
- 与 Obsidian 集成（生成双向链接）
- 与 Notion 集成（自动同步到 Notion 数据库）
- 与 Zotero 集成（导出为 BibTeX）

## 总结

AI Paper Scout 是一个通用的论文搜索与推荐工具，核心优势：
1. **通用化**：支持任意项目，通过配置灵活切换
2. **智能化**：LLM 理解项目需求，精准推荐相关论文
3. **可落地**：优先推荐有代码实现的论文
4. **双语化**：自动翻译，降低阅读门槛
5. **自动化**：支持定期推送，保持技术敏感度

实现周期：2-3 天（MVP），1 周（完整版）


**配置加载逻辑**：
1. 检查 `config.json` 是否存在
   - 不存在 → 提示用户运行 `cp config.example.json config.json` 并配置 API Key
2. 检查必需的 API Key（anthropic）
   - 缺失 → 尝试从环境变量 `ANTHROPIC_API_KEY` 读取
   - 仍缺失 → 报错退出，提示配置方法
3. 检查可选的 API Key（semantic_scholar, github）
   - 缺失 → 跳过对应平台，记录警告日志
   - semantic_scholar 缺失 → 仅使用 arXiv
   - github 缺失 → 代码实现维度得 0 分

**环境变量支持**：
- `ANTHROPIC_API_KEY` - Claude API（必需）
- `SEMANTIC_SCHOLAR_API_KEY` - Semantic Scholar API（可选）
- `GITHUB_TOKEN` - GitHub Search API（可选）


**GitHub Search 策略**：

1. **优先使用精确标识符**：
   - 如果论文有 arXiv ID，搜索：`arxiv:{arxiv_id}`
   - 如果论文有 DOI，搜索：`doi:{doi}`

2. **标题搜索（fallback）**：
   - 预处理标题：
     - 移除冠词（a, an, the）
     - 移除标点符号
     - 提取核心术语（前 5 个实词）
   - 搜索查询：`{processed_title} in:readme`

3. **结果筛选**：
   - Star > 50（避免低质量仓库）
   - README 包含论文标题关键词（相似度 > 0.7）
   - 如果找到多个仓库，按 Star 数排序取第一个


**LLM 打分错误处理（优化版）**：

1. **格式错误时重试**：
   - 第一次返回格式不符 → 重试一次，使用更严格的 prompt：
     ```
     你必须严格按照 JSON 格式返回：{"score": 数字, "reason": "文字"}
     不要添加任何其他内容。
     ```
   - 第二次仍失败 → 使用正则提取分数

2. **正则提取规则**：
   - 正则：`\b([0-3]?[0-9]|40)\b`（匹配 0-40 之间的整数）
   - 取第一个匹配的数字作为分数
   - 理由设为"格式错误，自动提取"

3. **无法提取时的处理**：
   - 默认给 10 分（低相关性，更保守）
   - 在最终输出中标注"⚠️ 相关性评分不可靠"
   - 记录错误日志，包含原始 LLM 响应


**图片提取 Fallback 失败判定**：

1. **arXiv HTML 版本判定**：
   - 访问 `https://arxiv.org/html/{arxiv_id}`
   - HTTP 404 → 无 HTML 版本，进入 fallback
   - HTTP 200 但无 `<img>` 标签 → 无图片，进入 fallback
   - 图片 URL 返回 404 → 标记为失败，进入 fallback

2. **PyMuPDF 提取判定**：
   - PDF 下载失败（HTTP 非 200）→ 失败
   - PDF 解析失败（PyMuPDF 抛异常）→ 失败
   - 提取到 0 张图片 → 失败
   - 成功提取 ≥ 1 张图片 → 成功，停止 fallback

3. **Semantic Scholar 预览图判定**：
   - API 返回 `openGraphImageUrl` 字段 → 成功
   - 字段为空或 null → 失败

4. **最终处理**：
   - 三层都失败 → 仍生成文档，标注"该论文暂无图片，请查看原文"
   - 无图片不影响文档生成，但在推荐理由中提示用户

