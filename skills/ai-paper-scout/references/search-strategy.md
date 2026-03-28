# 论文搜索策略

## 搜索来源

### 1. arXiv
- **URL**: https://arxiv.org/
- **API**: http://export.arxiv.org/api/query
- **优势**: 最全面的预印本库，更新快
- **搜索策略**:
  - 使用 API 直接搜索
  - 限制最近 6 个月
  - 优先分类: cs.AI, cs.LG, cs.CL, cs.CV
- **内容获取**: PDF 链接直接可用

### 2. Papers with Code
- **URL**: https://paperswithcode.com/
- **优势**: 有代码实现，可直接参考
- **搜索策略**:
  - 使用 WebSearch 搜索 "site:paperswithcode.com <关键词>"
  - 使用 WebFetch 获取页面内容
  - 提取 GitHub 链接和 star 数
- **内容获取**: 页面包含论文摘要和链接

### 3. Hugging Face Papers
- **URL**: https://huggingface.co/papers
- **优势**: 有 demo 和模型，易于实验
- **搜索策略**:
  - 使用 WebSearch 搜索 "site:huggingface.co/papers <关键词>"
  - 使用 WebFetch 获取论文详情
  - 提取 Space demo 链接
- **内容获取**: 页面包含完整摘要

### 4. Semantic Scholar
- **URL**: https://www.semanticscholar.org/
- **优势**: 学术搜索引擎，引用关系清晰
- **搜索策略**:
  - 使用 WebSearch 搜索 "site:semanticscholar.org <关键词>"
  - 使用 WebFetch 获取论文页面
  - 提取引用数和相关论文
- **内容获取**: 页面包含摘要和 PDF 链接

## 关键词生成策略

基于项目分析结果，生成 3-5 组关键词：

### 技术栈关键词
- 框架名 + 优化/加速/改进
- 例: "pytorch optimization", "react performance"

### 问题导向关键词
- 识别的瓶颈 + 解决方案
- 例: "latency reduction inference", "cold start recommendation"

### 领域特定关键词
- 产品类型 + AI 技术
- 例: "chatbot retrieval augmented generation", "image generation diffusion"

### 组合策略
- 技术栈 + 问题 + 方法
- 例: "transformer pytorch inference optimization"

## 论文筛选标准

- 发表时间: 最近 6 个月优先
- 引用数: 参考但不强制（新论文引用少）
- 代码可用性: 有代码实现优先
- 相关度: 与项目技术栈匹配度高

## 内容获取方法

1. **优先级**: arXiv PDF > HTML 版本 > 摘要
2. **PDF 处理**: 下载后使用 Read 工具读取
3. **HTML 处理**: 使用 WebFetch 直接获取
4. **失败处理**: 降级到摘要，标注"仅摘要"
