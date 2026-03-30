---
name: ai-paper-scout
description: 分析项目技术栈和架构，从 arXiv/Papers with Code/Hugging Face/Semantic Scholar 搜索 AI 前沿论文（获取完整内容），生成结合项目的落地指导方案。当用户提到「找 AI 论文」「前沿技术」「论文调研」「技术选型」「AI 落地」或提供仓库地址要求技术升级时使用。
---

# AI Paper Scout

分析项目技术栈，搜索相关 AI 前沿论文，生成落地指导方案。

## 进度可视化

使用 TaskCreate 和 TaskUpdate 创建任务卡片展示进度：

1. 开始时创建 3 个主任务：
   - "分析项目技术栈和架构"
   - "搜索 AI 前沿论文"
   - "生成落地指导文档"

2. 每完成一个阶段，立即用 TaskUpdate 标记为 completed

3. 在"生成落地指导文档"阶段，为每篇论文创建子任务：
   - "生成论文文档：{论文标题}"
   - 每生成一篇就标记完成

这样用户可以在终端看到实时进度卡片。

## 工作流程

### 阶段 1：项目分析

**输入识别**
- GitHub/GitLab URL → 克隆到临时目录
- 本地路径 → 直接分析

**技术栈识别**
运行 `python scripts/analyze_project.py <项目路径>` 自动检测，或手动读取：
- `package.json` / `requirements.txt` / `pyproject.toml` / `setup.py` / `go.mod` / `Cargo.toml` / `pom.xml` / `build.gradle` / `composer.json` / `Gemfile` 等依赖文件
- `README.md` / `docs/` 目录中的架构文档
- 主要代码文件（识别框架、库的 import 语句）

提取：
- 编程语言和版本
- 核心框架（React/Vue/Django/FastAPI/Spring 等）
- AI/ML 相关库（TensorFlow/PyTorch/LangChain/OpenAI SDK 等）
- 数据库和中间件
- 部署架构（Docker/K8s/Serverless）

**产品架构理解**
从 README、文档、代码结构推断：
- 产品类型（Web 应用/API 服务/数据管道/AI 应用等）
- 核心功能模块
- 数据流和处理逻辑

**瓶颈和问题识别**
分析可能的技术瓶颈：
- 性能问题（大规模数据处理、实时性要求）
- 可扩展性限制
- AI/ML 能力缺失或落后
- 用户体验痛点

### 阶段 2：论文搜索

**关键词生成**
基于项目分析，生成 3-5 组搜索关键词：
- 技术栈相关（如 "transformer optimization pytorch"）
- 问题导向（如 "real-time inference latency reduction"）
- 领域特定（如 "recommendation system cold start"）

**多源搜索**
并行搜索以下来源，总计筛选出最相关的 5-10 篇：

1. **arXiv + Semantic Scholar**（通过 `scripts/search_papers.py`）
   - 运行 `python scripts/search_papers.py "<关键词>" --source all`
   - arXiv：默认搜索最近 3 个月，按提交日期排序
   - Semantic Scholar：搜索最近 1 年，按引用数排序
   - 自动计算每篇论文的时效性和前沿性评分
   - 按前沿性评分排序后返回

2. **Papers with Code**（通过 WebSearch + WebFetch）
   - 搜索有代码实现的论文
   - 获取 GitHub star 数作为参考

3. **Hugging Face Papers**（通过 WebSearch + WebFetch）
   - 搜索 huggingface.co/papers
   - 优先有 Space demo 的论文

详细用法见 `references/search-strategy.md`。

**时效性和前沿性判断**
每篇论文自动标注：
- **发布时间**：显示具体日期和距今天数（如 "2024-03-15 (15天前)"）
- **分类标签**：
  - 🔥 最新突破（30天内）
  - ⚡ 近期热点（31-90天）
  - 📈 半年内（91-180天）
  - 📚 一年内（181-365天）
  - 📖 经典方法（1年以上）
- **前沿性评分**（0-100分）：综合时效性（70%权重）和引用数（30%权重）
- 搜索结果按前沿性评分从高到低排序

**记忆去重**
- 使用 `scripts/paper_memory.py` 按项目记录已生成的论文
- 每个项目有独立的记忆文件（存储在 `~/.claude/memory/ai-paper-scout/{项目hash}.json`）
- 根据标题和作者生成唯一 ID
- 过滤掉该项目已生成过的论文，只保留新论文
- 每次运行生成 5 篇新论文的落地文档

**论文内容获取**
对每篇论文：
- 获取 PDF 链接（arXiv/直接下载）
- 使用 WebFetch 读取论文全文（如果是 HTML 版本）
- 如果是 PDF，下载后使用 Read 工具读取内容
- 提取：标题、作者、发表时间、摘要、核心方法、实验结果、代码链接

### 阶段 3：生成落地文档

为每篇论文生成独立的落地指导文档，文件名直接使用中文标题：`{论文中文标题}.md`

例如：`多层记忆架构在企业AI助理中的应用.md`

**文档格式规范**：严格遵循 `references/document-template.md` 中定义的统一格式，包括：

- 📊 论文信息表格（含时效性信息）
- 🎯 研究背景
- 💡 核心创新点
- 🔬 技术深度解析（含实验结果对比表）
- 🎯 项目应用分析（含适配性评估表）
- 🚀 落地实施方案（5-8步，含风险评估表）
- 💻 代码示例和相关资源
- 📝 总结（含推荐指数和实施优先级）

所有表格必须对齐，章节使用统一 emoji，代码块指定语言。详见模板文件。

## 输出文件

每次运行生成 5 个独立的 markdown 文件，保存到 `ai-paper-scout-output/` 文件夹：
- `{论文中文标题}.md`
- `{论文中文标题}.md`
- `{论文中文标题}.md`
- `{论文中文标题}.md`
- `{论文中文标题}.md`

**记忆机制**：
- 已生成的论文记录在 `~/.claude/memory/ai-paper-scout/` 目录下
- 同一篇论文（相同标题和作者）只生成一次
- 每次运行自动过滤已生成的论文，确保输出的都是新内容

## 使用示例

**示例 1：GitHub 仓库**
```
用户：帮我找一些 AI 论文来优化这个项目 https://github.com/user/ml-platform
```

**示例 2：本地项目**
```
用户：分析 ./my-app 项目，找相关的前沿 AI 技术论文
```

**示例 3：特定问题**
```
用户：我们的推荐系统冷启动问题很严重，帮我找论文看看有什么新方法
```

## 注意事项

- 论文搜索默认优先最近 3 个月的成果，可通过 `--months` 参数调整
- 每篇论文都会显示明确的发布时间、距今天数和分类标签
- 前沿性评分帮助快速识别最具价值的论文（综合时效性和影响力）
- 如果某个来源无法访问，跳过并从其他来源补充
- PDF 下载失败时，尝试获取 HTML 版本或摘要
- 关键词生成要结合项目实际问题，不要泛泛而谈
- 落地建议必须具体可执行，避免空洞的建议
- 优先级评估要客观，考虑团队实际能力

