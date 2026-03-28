# AI Paper Scout - 实现计划

## 概述

基于设计文档 `2026-03-28-ai-paper-scout-design.md` 创建的实现计划。

**目标**：实现一个通用的 AI 论文搜索与推荐 skill，支持多平台搜索、智能打分、双语翻译。

**实现策略**：分 4 个 Phase 渐进式开发，每个 Phase 可独立测试和交付。

## Phase 1：核心搜索功能（MVP）

**目标**：实现基础的论文搜索、打分、翻译功能，可以手动触发查询。

**预估工时**：2-3 天

### 任务清单

#### 1.1 项目初始化
- [ ] 创建目录结构（skills/ai-paper-scout/）
- [ ] 创建 config.example.json 模板
- [ ] 创建 .gitignore（排除 config.json）
- [ ] 创建 requirements.txt（核心依赖）

#### 1.2 配置管理模块
- [ ] 实现 scripts/config_loader.py
  - 加载 config.json
  - 环境变量 fallback（ANTHROPIC_API_KEY 等）
  - 缺失配置时的友好提示
- [ ] 单元测试：配置加载逻辑

#### 1.3 arXiv API 集成
- [ ] 实现 scripts/search_papers.py 的 search_arxiv()
  - 使用 feedparser 解析 arXiv RSS
  - 支持关键词搜索
  - 支持时间范围过滤（最近 6 个月）
- [ ] 单元测试：arXiv 搜索

#### 1.4 Semantic Scholar API 集成
- [ ] 实现 scripts/search_papers.py 的 search_semantic_scholar()
  - 调用 Semantic Scholar API
  - 获取引用数、影响力分数
- [ ] 单元测试：Semantic Scholar 搜索

#### 1.5 论文去重
- [ ] 实现 scripts/search_papers.py 的 deduplicate_papers()
  - 基于 arXiv ID / DOI / 标题相似度去重
  - 使用 Levenshtein 距离计算标题相似度
- [ ] 单元测试：去重逻辑

#### 1.6 LLM 打分模块（仅相关性）
- [ ] 实现 scripts/score_papers.py 的 score_paper()
  - 调用 Claude API 评估相关性（0-40分）
  - 实现重试机制（格式错误时）
  - 正则提取分数的 fallback
- [ ] 单元测试：打分逻辑

#### 1.7 基础翻译功能
- [ ] 实现 scripts/translate_paper.py 的 translate_content()
  - 调用 Claude Haiku 翻译摘要和关键段落
  - 保留专有名词（Transformer、BERT 等）
- [ ] 单元测试：翻译逻辑

#### 1.8 Markdown 文档生成
- [ ] 实现 scripts/translate_paper.py 的 generate_markdown()
  - 生成英文版 Markdown
  - 生成中文版 Markdown
  - 保存到 output/{project_name}/papers/
- [ ] 单元测试：文档生成

#### 1.9 主流程整合
- [ ] 实现 scripts/main.py
  - 命令行参数解析（--keywords, --project）
  - 调用搜索 → 去重 → 打分 → 翻译 → 生成文档
- [ ] 集成测试：完整流程

#### 1.10 SKILL.md 编写
- [ ] 编写用户手册
  - 安装说明
  - 配置说明
  - 使用示例

**Phase 1 交付物**：
- 可手动触发的论文搜索工具
- 支持 arXiv + Semantic Scholar
- 基础打分（仅相关性）
- 双语 Markdown 输出


## Phase 2：完整打分与代码集成

**目标**：实现 GitHub Search 集成、完整的 4 维度打分、图片提取。

**预估工时**：1-2 天

### 任务清单

#### 2.1 GitHub Search API 集成
- [ ] 实现 scripts/search_papers.py 的 search_github_repo()
  - 优先使用 arXiv ID / DOI 搜索
  - Fallback：标题预处理 + README 搜索
  - 结果筛选（Star > 50，相似度 > 0.7）
- [ ] 单元测试：GitHub 搜索

#### 2.2 完整打分逻辑
- [ ] 扩展 scripts/score_papers.py
  - 代码实现维度（30分）
  - 学术质量维度（20分）
  - 时效性维度（10分）
- [ ] 单元测试：4 维度打分

#### 2.3 图片提取模块
- [ ] 实现 scripts/extract_images.py
  - arXiv HTML 图片提取
  - PyMuPDF PDF 图片提取（fallback）
  - Semantic Scholar 预览图（fallback）
- [ ] 单元测试：图片提取

#### 2.4 更新 Markdown 模板
- [ ] 添加图片引用
- [ ] 添加代码仓库链接
- [ ] 添加综合得分展示

**Phase 2 交付物**：
- 完整的 4 维度打分
- GitHub 代码仓库查找
- 图片 URL 提取


## Phase 3：项目集成

**目标**：实现项目关键词自动提取、推荐缓存、配置管理。

**预估工时**：1 天

### 任务清单

#### 3.1 项目关键词提取
- [ ] 实现 scripts/extract_keywords.py
  - 读取项目 README.md、CLAUDE.md
  - 使用 LLM 提取技术关键词
  - 缓存到 memory/projects/{project_name}/keywords.json（7天）
- [ ] 单元测试：关键词提取

#### 3.2 推荐缓存机制
- [ ] 实现 scripts/cache_manager.py
  - 记录已推荐论文（memory/projects/{project_name}/recommended.json）
  - 去重逻辑（避免重复推荐）
  - 30 天自动清理
- [ ] 单元测试：缓存管理

#### 3.3 "为什么推荐"生成
- [ ] 实现 scripts/score_papers.py 的 generate_recommendation_reason()
  - LLM 生成推荐理由（结合项目需求和技术实现）
  - 添加到 Markdown 模板
- [ ] 单元测试：推荐理由生成

**Phase 3 交付物**：
- 自动分析项目技术栈
- 推荐缓存避免重复
- 个性化推荐理由


## Phase 4：定期推送

**目标**：支持定期推送模式，提供调度配置文档。

**预估工时**：0.5 天

### 任务清单

#### 4.1 推送消息格式化
- [ ] 实现 scripts/format_digest.py
  - 生成推送消息（Markdown 格式）
  - 包含论文摘要、推荐理由、文档链接
- [ ] 单元测试：消息格式化

#### 4.2 调度配置文档
- [ ] 编写 docs/scheduling-guide.md
  - 系统 cron 配置示例
  - systemd timer 配置示例（Linux）
  - launchd 配置示例（macOS）

#### 4.3 命令行参数扩展
- [ ] 扩展 scripts/main.py
  - 添加 --weekly-digest 参数
  - 添加 --min-score 参数

**Phase 4 交付物**：
- 定期推送功能
- 调度配置文档


## 关键文件清单

### 核心模块
- `scripts/config_loader.py` - 配置加载（环境变量 fallback）
- `scripts/search_papers.py` - 多平台搜索（arXiv + Semantic Scholar + GitHub）
- `scripts/score_papers.py` - LLM 打分（4 维度）
- `scripts/translate_paper.py` - 翻译 + Markdown 生成
- `scripts/extract_keywords.py` - 项目关键词提取
- `scripts/extract_images.py` - 图片提取（3 层 fallback）
- `scripts/cache_manager.py` - 推荐缓存管理
- `scripts/format_digest.py` - 推送消息格式化
- `scripts/main.py` - 主入口

### 配置文件
- `config.example.json` - 配置模板
- `.gitignore` - 排除 config.json
- `requirements.txt` - 依赖列表

### 文档
- `SKILL.md` - 用户手册
- `docs/scheduling-guide.md` - 调度配置指南


## 测试策略

### 单元测试
- 每个模块独立测试
- 使用 pytest 框架
- Mock 外部 API 调用

### 集成测试
- Phase 1 结束：完整流程测试（搜索 → 打分 → 翻译 → 生成）
- Phase 2 结束：GitHub 集成测试
- Phase 3 结束：项目关键词提取测试

### 手动测试
- 使用 boss-agi 项目作为测试用例
- 验证生成的 Markdown 文档质量
- 验证推荐理由的准确性


## 风险与依赖

### 外部依赖风险
- **arXiv API 限流**：3秒/次，需实现重试机制
- **Semantic Scholar API**：需注册获取 API Key
- **GitHub API**：需 Token，限流 5000次/小时
- **Claude API 成本**：单次搜索约 $0.31

### 技术风险
- **LLM 返回格式不稳定**：已实现重试 + 正则 fallback
- **论文标题过长**：GitHub 搜索需预处理
- **图片提取失败率**：三层 fallback 降低风险

### 依赖库
```
requests
feedparser
anthropic
python-dateutil
Levenshtein
PyMuPDF
```

