---
name: ai-paper-scout
description: 搜索前沿 AI 论文，生成英文文档后由 Claude 翻译为中文。当需要搜索论文、查找 AI 最新研究、或阅读 arXiv 论文时使用。
---

# AI Paper Scout

搜索 arXiv 和 Semantic Scholar 上的前沿 AI 论文，使用 LLM 智能打分，生成英文文档，然后由 Claude 翻译为中文并添加落地分析。

## 使用

在 Claude Code 中直接调用：

```
/ai-paper-scout 搜索 "multimodal reasoning" 相关论文
/ai-paper-scout 为当前项目推荐最新论文
```

## 工作流程

1. **项目分析**：自动分析项目文档，提炼痛点/需求/关键词
2. **用户确认**：展示分析结果，用户确认或修改
3. **记忆比对**：保存分析结果，下次一致则跳过确认
4. **多平台搜索**：arXiv + Semantic Scholar + OpenAlex + CORE
5. **正文验证**：下载 PDF，验证完整性（≥1000字）
6. **深度评分**：带项目上下文的相关性评分 + 学术质量 + 时效性
7. **严格过滤**：总分≥60 且 相关性≥35
8. **三文档生成**：英文原文 + 中文翻译 + 落地分析

---

# 实现指南

当用户请求搜索论文时，按以下步骤执行：

## 1. 创建任务卡片

使用 TaskCreate 创建进度追踪任务：

```
TaskCreate:
- subject: "分析项目"
  description: "自动分析项目文档，提炼痛点/需求/关键词"
  activeForm: "分析项目中"

- subject: "用户确认"
  description: "展示分析结果，等待用户确认"
  activeForm: "等待确认"

- subject: "搜索论文"
  description: "多源并行搜索"
  activeForm: "搜索中"

- subject: "验证正文"
  description: "下载PDF并验证完整性"
  activeForm: "验证正文"

- subject: "深度评分"
  description: "带项目上下文评分"
  activeForm: "评分中"

- subject: "生成三文档"
  description: "生成英文/中文/落地三份文档"
  activeForm: "生成文档中"
```
  activeForm: "搜索 Semantic Scholar"

- subject: "搜索 OpenAlex"
  description: "从开放学术图谱搜索论文"
  activeForm: "搜索 OpenAlex"

- subject: "搜索 CORE"
  description: "从开放获取论文库搜索"
  activeForm: "搜索 CORE"

- subject: "去重与评分"
  description: "合并结果、去重、3维度智能打分"
  activeForm: "评分中"

- subject: "翻译与生成文档"
  description: "翻译为中文并生成双语 Markdown"
  activeForm: "翻译中"
```

## 2. 解析用户意图

识别以下模式：
- 明确关键词：`搜索 "XXX" 相关论文` → 使用指定关键词
- 当前项目：`为当前项目推荐` → 使用 `auto` 自动提取
- 周报模式：`生成周报` → 添加 `--weekly-digest`

## 3. 执行搜索并更新任务状态

在执行每个步骤时，使用 TaskUpdate 更新对应任务状态：

**步骤 1 - 提取关键词**：
```
TaskUpdate: 任务1 → in_progress
执行关键词提取
TaskUpdate: 任务1 → completed
```

**步骤 2-5 - 搜索各数据源**：
```
TaskUpdate: 任务2 → in_progress
执行 arXiv 搜索
TaskUpdate: 任务2 → completed (在描述中补充"找到 X 篇")

TaskUpdate: 任务3 → in_progress
执行 Semantic Scholar 搜索
TaskUpdate: 任务3 → completed (在描述中补充"找到 X 篇")

... 依次处理 OpenAlex 和 CORE
```

**步骤 6 - 评分**：
```
TaskUpdate: 任务6 → in_progress
执行去重、打分、过滤
TaskUpdate: 任务6 → completed (在描述中补充"去重后 X 篇，高分 Y 篇")
```

**步骤 7 - 生成英文文档**：
```
TaskUpdate: 任务7 → in_progress
生成英文 Markdown 文档
TaskUpdate: 任务7 → completed (在描述中补充"已生成 X 篇英文文档")
```

**步骤 8 - Claude 翻译**：
```
搜索脚本完成后，由 Claude 执行：
1. 读取每篇英文文档
2. 翻译为中文
3. 生成中文版 Markdown
4. 添加与项目的关联分析和落地路径
```

## 4. 执行命令

```bash
cd skills/ai-paper-scout
python3 scripts/main.py --keywords "<关键词或auto>" --project "<项目名>" [--weekly-digest] [--min-score N]
```

参数说明：
- `--keywords`: 用户指定的关键词，或 `auto` 自动提取
- `--project`: 当前工作目录名称
- `--weekly-digest`: 如果用户要求周报则添加
- `--min-score`: 默认 60，可根据用户要求调整

## 5. 翻译和落地分析

搜索脚本完成后，Claude 会：

1. **读取英文文档**：从 `output/{project}/papers/` 读取生成的英文文档
2. **翻译为中文**：逐篇翻译论文标题、摘要和全文
3. **生成中文版**：保存为 `{title}-cn.md`
4. **落地分析**：为每篇论文生成与项目的关联分析和实施路径

## 6. 展示结果

执行完成后，告知用户：
- 找到多少篇论文
- 过滤后推荐多少篇
- 文档保存位置
- 如果是周报模式，提供周报文件路径

## 配置

在 Claude Code 中运行无需配置。

## 输出

文档保存到 `output/{project}/papers/{中文标题}/`：

```
output/{project}/papers/
└── 大模型推理优化技术综述/
    ├── 大模型推理优化技术综述-en.md      # 英文原文
    ├── 大模型推理优化技术综述-cn.md      # 中文翻译
    └── 大模型推理优化技术综述-落地.md    # 落地分析
```

**英文原文（-en.md）**：
- 论文标题、作者、发布时间
- 评分详情
- 完整英文摘要和正文

**中文翻译（-cn.md）**：
- 中文标题、作者、发布时间
- 评分详情
- 完整中文摘要和正文

**落地分析（-落地.md）**：
- 与项目的关联
- 可落地的功能
- 实施路径（分阶段）
- 技术风险和预期收益

## 评分标准

**3 维度打分（总分 100）**：
- 相关性（0-50分）：LLM 评估与项目的相关度（带项目上下文）
- 学术质量（0-30分）：基于引用数
- 时效性（0-20分）：发布时间越近分数越高

**过滤条件**：
- 总分 ≥ 60
- 相关性 ≥ 35（新增，确保高相关性）
- 正文完整性 ≥ 1000 字

## 记忆功能

项目分析结果保存在 `memory/project_analysis.json`：
- 首次运行：分析项目并保存
- 再次运行：比对历史分析，一致则跳过确认

## 命令行使用（可选）

```bash
cd skills/ai-paper-scout
pip install -r requirements.txt

# 基础搜索
python scripts/main.py --keywords "transformer" --project my-project

# 自动提取关键词 + 周报
python scripts/main.py --keywords auto --project my-project --weekly-digest
```

参数：
- `--keywords`: 搜索关键词，或 `auto` 自动提取
- `--project`: 项目名称
- `--max-results`: 每个平台最大结果数（默认 10）
- `--weekly-digest`: 生成周报文件
- `--min-score`: 最低分数阈值（默认 60）
