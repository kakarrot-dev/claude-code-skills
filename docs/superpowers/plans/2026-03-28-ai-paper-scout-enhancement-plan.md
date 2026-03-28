# ai-paper-scout 增强实施计划

**基于设计文档**: `docs/superpowers/specs/2026-03-28-ai-paper-scout-enhancement-design.md`
**创建日期**: 2026-03-28
**预计总时间**: 8周

## 概述

本计划将 ai-paper-scout 从当前版本升级为支持完整 PDF 解析、多 Agent 并行、优化评分算法的增强版本。

## Phase 1: 优化评分 + 关键词提取（2周）

### 目标
- 实现新评分算法（相关性60 + 时效40）
- 增强项目分析模块（提取 AI 领域关键词）

### 任务清单

#### 1.1 修改评分模块
**文件**: `skills/ai-paper-scout/scripts/score_papers.py`

- [ ] 移除引用数评分逻辑
- [ ] 实现关键词匹配评分（30分）
  - 每个关键词匹配：+5分
  - 标题/摘要中出现：额外+2分
- [ ] 调整时效性权重（40分）
  - 1个月内：40分
  - 3个月内：30分
  - 6个月内：20分
  - 1年内：10分
  - 1年以上：0分
- [ ] 更新过滤条件
  - 总分 ≥ 60
  - 相关性 ≥ 35
  - 发布时间 ≤ 1年

#### 1.2 增强项目分析模块
**文件**: `skills/ai-paper-scout/scripts/project_analyzer.py`

- [ ] 优化 prompt，提取 AI 领域关键词
  - 识别技术术语（如 "transformer", "RLHF"）
  - 区分项目名称和技术关键词
- [ ] 添加技术栈识别
  - 从 package.json/pyproject.toml 提取
  - 从代码文件推断
- [ ] 更新输出格式
  ```json
  {
    "ai_keywords": [...],
    "tech_stack": [...],
    "pain_points": [...],
    "requirements": [...],
    "context": "..."
  }
  ```

#### 1.3 测试验证
- [ ] 用 3 个不同类型项目测试
- [ ] 验证关键词提取准确性
- [ ] 调整评分阈值
- [ ] 对比新旧评分结果

### 交付物
- 新评分算法代码
- 增强的项目分析模块
- 测试报告

## Phase 2: PDF 解析 + 存储（3周）

### 目标
- 实现完整 PDF 解析（文本、图片、表格）
- 保存原始 PDF（中文标题命名）

### 任务清单

#### 2.1 创建 PDF 解析模块
**新文件**: `skills/ai-paper-scout/scripts/pdf_parser.py`

- [ ] 安装依赖
  ```bash
  pip install PyMuPDF pdfplumber
  ```
- [ ] 实现文本提取
  - 按页提取
  - 识别章节结构（# ## ###）
- [ ] 实现图片提取
  - 提取所有图片
  - 保存为 PNG
  - 生成图片索引
- [ ] 实现表格识别
  - 使用 pdfplumber
  - 转换为 markdown 表格

#### 2.2 集成到文档生成模块
**文件**: `skills/ai-paper-scout/scripts/document_generator.py`

- [ ] 集成 PDF 解析
  - 调用 pdf_parser.py
  - 处理解析结果
- [ ] 保存原始 PDF
  - 下载到输出目录
  - 使用中文标题命名
  - 处理文件名长度限制
- [ ] 图片路径处理
  - 创建 images/ 子目录
  - 在 markdown 中正确引用

#### 2.3 测试验证
- [ ] 测试不同格式 PDF
  - 单栏/双栏
  - 有图表/无图表
  - 不同页数
- [ ] 验证图表提取质量
- [ ] 处理边界情况

### 交付物
- PDF 解析模块
- 集成代码
- 测试用例

## Phase 3: Agent 并行（2周）

### 目标
- 搜索和文档生成并行化
- 提升整体执行效率

### 任务清单

#### 3.1 创建搜索 Agent
**新文件**: `skills/ai-paper-scout/agents/`

- [ ] 创建 4 个搜索 Agent 脚本
  - `search_arxiv_agent.py`
  - `search_semantic_agent.py`
  - `search_openalex_agent.py`
  - `search_core_agent.py`
- [ ] 实现结果合并逻辑
- [ ] 处理 Agent 通信

#### 3.2 创建文档生成 Agent
**新文件**: `skills/ai-paper-scout/agents/generate_docs_agent.py`

- [ ] 实现单论文处理逻辑
  - PDF 解析
  - 翻译
  - 生成 3 份文档
- [ ] 实现并行调度
- [ ] 错误处理和重试

#### 3.3 集成到主流程
**文件**: `skills/ai-paper-scout/scripts/main.py`

- [ ] 集成搜索 Agent 调用
- [ ] 集成文档生成 Agent 调用
- [ ] 添加 Agent 超时处理
- [ ] 性能监控

### 交付物
- Agent 模块代码
- 性能对比报告

## Phase 4: 任务卡片可视化（1周）

### 目标
- 执行过程中展示进度

### 任务清单

#### 4.1 集成任务卡片
**文件**: `skills/ai-paper-scout/scripts/main.py`

- [ ] 添加 TaskCreate 调用
  - 项目分析
  - 搜索论文
  - 验证正文
  - 深度评分
  - 生成文档
- [ ] 添加 TaskUpdate 调用
  - 标记 in_progress
  - 标记 completed
  - 更新描述
- [ ] 细化任务粒度

### 交付物
- 可视化集成代码

## 验收标准

- [ ] 新评分算法正常工作
- [ ] AI 关键词提取准确
- [ ] PDF 完整解析（文本+图表）
- [ ] 原始 PDF 正确保存
- [ ] Agent 并行正常运行
- [ ] 任务卡片正确显示
- [ ] 整体性能提升 70%

## 风险与应对

| 风险 | 应对方案 |
|------|----------|
| PDF 解析失败率高 | 降级为纯文本提取 |
| Agent 协调复杂 | 先实现串行，再优化并行 |
| 性能提升不达标 | 调整并行粒度 |
