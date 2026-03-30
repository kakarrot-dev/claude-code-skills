---
name: ai-paper-scout
description: 分析项目技术栈和架构，从 arXiv/Papers with Code/Hugging Face/Semantic Scholar 搜索 AI 前沿论文（获取完整内容），生成结合项目的落地指导方案。当用户提到「找 AI 论文」「前沿技术」「论文调研」「技术选型」「AI 落地」或提供仓库地址要求技术升级时使用。
---

# AI Paper Scout

分析项目技术栈，搜索相关 AI 前沿论文，生成落地指导方案。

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
   - arXiv：按提交日期过滤最近 6 个月，优先 cs.AI/cs.LG/cs.CL
   - Semantic Scholar：按引用数排序，自动去重
   - 脚本会聚合两个源并去重返回

2. **Papers with Code**（通过 WebSearch + WebFetch）
   - 搜索有代码实现的论文
   - 获取 GitHub star 数作为参考

3. **Hugging Face Papers**（通过 WebSearch + WebFetch）
   - 搜索 huggingface.co/papers
   - 优先有 Space demo 的论文

详细用法见 `references/search-strategy.md`。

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

为每篇论文生成独立的落地指导文档，文件名使用中文标题：`{序号}-{论文中文标题}.md`

例如：`01-多层记忆架构在企业AI助理中的应用.md`

每个文档包含：

**1. 论文概述**
- 标题、作者、发表时间、论文链接、代码链接
- 研究背景和动机
- 核心创新点

**2. 技术深度解析**
- 关键技术方法详解
- 算法原理和架构
- 实验结果和性能数据
- 与现有方法的对比

**3. 项目应用分析**
- 当前项目的哪个问题可以用这篇论文解决
- 为什么这个方法适合当前项目
- 能提升项目的哪方面能力（性能/准确率/用户体验/成本等）
- 预期提升幅度

**4. 落地实施方案**
- 详细实施步骤（5-8 步）
- 每步的技术要点和注意事项
- 需要的资源（人力、时间、基础设施、预算）
- 技术风险和缓解措施

**5. 代码示例和参考**
- 核心代码片段（如果论文有开源实现）
- 相关代码仓库链接
- 可复用的工具和库

## 输出文件

每次运行生成 5 个独立的 markdown 文件，保存到 `ai-paper-scout-output/` 文件夹：
- `01-{论文中文标题}.md`
- `02-{论文中文标题}.md`
- `03-{论文中文标题}.md`
- `04-{论文中文标题}.md`
- `05-{论文中文标题}.md`

另外生成一个 `README.md` 索引文件，列出本次生成的论文和优先级建议。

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

- 论文搜索优先最近 6 个月的成果
- 如果某个来源无法访问，跳过并从其他来源补充
- PDF 下载失败时，尝试获取 HTML 版本或摘要
- 关键词生成要结合项目实际问题，不要泛泛而谈
- 落地建议必须具体可执行，避免空洞的建议
- 优先级评估要客观，考虑团队实际能力

