# 输出模板

## 单篇论文落地文档模板

文件名：`{序号}-{论文简称}.md`

```markdown
# {论文标题}

## 1. 论文概述

**基本信息**
- 标题: {title}
- 作者: {authors}
- 发表时间: {date}
- 论文链接: {url}
- PDF 链接: {pdf_url}
- 代码仓库: {code_url}

**研究背景**
{background}

**核心创新点**
- {innovation_1}
- {innovation_2}
- {innovation_3}

---

## 2. 技术深度解析

### 关键技术方法
{method_description}

### 算法原理
{algorithm_details}

### 架构设计
{architecture}

### 实验结果
- 数据集: {dataset}
- 性能指标: {metrics}
- 对比基线: {baseline}
- 提升幅度: {improvement}

---

## 3. 项目应用分析

### 解决的项目问题
**当前问题**: {current_problem}

**为什么适合**: {why_suitable}

### 能力提升
- **提升方面**: {capability_area}
- **预期效果**: {expected_improvement}
- **量化指标**: {quantified_metrics}

---

## 4. 落地实施方案

### 实施步骤

**步骤 1**: {step_1_title}
- 具体操作: {step_1_detail}
- 技术要点: {step_1_key_points}
- 注意事项: {step_1_notes}

[重复 5-8 步]

### 资源需求
- 人力: {manpower}
- 时间: {timeline}
- 基础设施: {infrastructure}
- 预算: {budget}

### 技术风险
- 风险 1: {risk_1} → 缓解: {mitigation_1}
- 风险 2: {risk_2} → 缓解: {mitigation_2}

---

## 5. 代码示例和参考

### 核心代码片段
\`\`\`python
{code_snippet}
\`\`\`

### 相关资源
- 官方仓库: {official_repo}
- 参考实现: {reference_impl}
- 工具库: {tools}
```

## README.md 索引模板

```markdown
# AI Paper Scout - {project_type}论文调研报告

**项目背景**：{project_description}，技术栈 {tech_stack}
**核心痛点**：{problems}
**生成时间**：{timestamp}
**论文数量**：5 篇

---

## 论文索引

| 序号 | 论文中文标题 | 原始标题 | 来源 | 发表时间 | 优先级 |
|------|-------------|---------|------|---------|--------|
| 01 | [{cn_title_1}](./{filename_1}) | {en_title_1} | {venue_1} | {date_1} | ⭐⭐⭐⭐⭐ |
| ... | ... | ... | ... | ... | ... |

---

## 优先级建议

### 立即实施（1-2 个月内）
- 论文 XX：理由，预期效果

### 中期实施（2-4 个月）
- 论文 XX：理由，依赖条件

### 长期演进（4-6 个月）
- 论文 XX：理由，架构方向

---

## 技术栈适配说明

| 论文 | {tech_1} | {tech_2} | {tech_3} |
|------|----------|----------|----------|
| 01 | 适配说明 | 适配说明 | 适配说明 |
```
