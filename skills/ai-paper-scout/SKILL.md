---
name: ai-paper-scout
description: 搜索前沿 AI 论文并翻译为简体中文，双语双文档存储到项目目录。当需要搜索论文、翻译 paper、查找 AI 最新研究、或阅读 arXiv 论文时使用。
---

# AI Paper Scout

搜索 arXiv 和 Semantic Scholar 上的前沿 AI 论文，使用 LLM 智能打分，翻译为简体中文，生成双语 Markdown 文档。

## 使用

在 Claude Code 中直接调用：

```
/ai-paper-scout 搜索 "multimodal reasoning" 相关论文
/ai-paper-scout 为当前项目推荐最新论文
/ai-paper-scout 生成本周论文周报
```

## 工作流程

1. **关键词提取**：自动分析项目文档（README/CLAUDE.md）提取技术关键词
2. **多平台搜索**：arXiv + Semantic Scholar + GitHub
3. **智能打分**：4 维度评分（相关性 + 代码 + 质量 + 时效）
4. **去重过滤**：避免重复推荐（30天缓存）
5. **双语翻译**：生成中英文 Markdown 文档
6. **推荐理由**：个性化说明为什么推荐

---

# 实现指南

当用户请求搜索论文时，按以下步骤执行：

## 1. 解析用户意图

识别以下模式：
- 明确关键词：`搜索 "XXX" 相关论文` → 使用指定关键词
- 当前项目：`为当前项目推荐` → 使用 `auto` 自动提取
- 周报模式：`生成周报` → 添加 `--weekly-digest`

## 2. 执行搜索

```bash
cd skills/ai-paper-scout
python3 scripts/main.py --keywords "<关键词或auto>" --project "<项目名>" [--weekly-digest] [--min-score N]
```

参数说明：
- `--keywords`: 用户指定的关键词，或 `auto` 自动提取
- `--project`: 当前工作目录名称
- `--weekly-digest`: 如果用户要求周报则添加
- `--min-score`: 默认 60，可根据用户要求调整

## 3. 展示结果

执行完成后，告知用户：
- 找到多少篇论文
- 过滤后推荐多少篇
- 文档保存位置
- 如果是周报模式，提供周报文件路径

## 配置

在 Claude Code 中运行无需配置。

## 输出

文档保存到 `output/{project}/papers/`：

- `{arxiv_id}-en.md` - 英文版
- `{arxiv_id}-cn.md` - 中文版
- `digest-{date}.md` - 周报

## 评分标准

**4 维度打分（总分 100）**：
- 相关性（0-40分）：LLM 评估与项目的相关度
- 代码实现（0-30分）：是否有 GitHub 代码仓库
- 学术质量（0-20分）：基于引用数
- 时效性（0-10分）：发布时间越近分数越高

默认过滤阈值：60 分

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
