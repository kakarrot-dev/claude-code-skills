# ai-paper-scout 增强设计方案 v2

**日期**: 2026-03-28
**版本**: v2（修正版）
**预计时间**: 6周

## 修正说明

本版本修正了 v1 的7个关键问题：
1. 明确架构定位为 Claude Code Skill
2. 优先使用 API 正文，PDF 解析只是兜底
3. 完整的数据结构迁移计划
4. 保留质量维度，不过度偏向新论文
5. PDF 解析目标务实（80%可用）
6. 使用稳定 ID 做物理路径
7. 去除不切实际的性能预测

## 一、架构定位

### Claude Code Skill 模式

**执行主体**: SKILL.md 中的 Claude
**工具层**: Python 脚本（纯数据处理）

```
SKILL.md (Claude 执行)
├─ 调用 TaskCreate/TaskUpdate（进度展示）
├─ 调用 Agent（并行搜索/文档生成）
├─ 调用 Bash 执行 Python 脚本
│   ├─ search_papers.py（搜索）
│   ├─ extract_fulltext.py（正文获取）
│   ├─ score_papers.py（评分）
│   └─ document_generator.py（文档生成）
└─ 调用 SendMessage（Agent 通信）
```

**关键原则**:
- Python 脚本不调用 Claude Code 工具
- 所有编排由 SKILL.md 完成
- Python 只负责数据处理和 API 调用

## 二、数据源策略

### 新增数据源（第一梯队）

**优先级排序**（按正文获取难度）：

| 数据源 | 正文获取 | API | 优先级 |
|--------|---------|-----|--------|
| arXiv | PDF | ✅ | P0 |
| PMLR | HTML/PDF | ✅ | P0 |
| ACL Anthology | PDF | ✅ | P0 |
| CVF Open Access | PDF | ✅ | P0 |
| JMLR | PDF | ✅ | P1 |
| OpenReview | HTML | ✅ | P1 |

**保留但降级**：
- Semantic Scholar（元数据聚合）
- OpenAlex（元数据聚合）
- CORE（补充）

### 正文获取策略

**三级降级**：
1. **API 正文**（优先）
   - PMLR、OpenReview 有 HTML API
   - 直接获取，无需解析

2. **PDF 下载**（次选）
   - arXiv、ACL、CVF、JMLR
   - 简单文本提取

3. **仅摘要**（兜底）
   - 无正文源
   - 标注"仅摘要"

## 三、评分系统（修正版）

### 新评分公式

```
总分 = 相关性（50分）+ 质量（30分）+ 时效性（20分）
```

### 相关性（50分）

- **基础相关性（25分）**: LLM 评估与项目相关度
- **关键词匹配（25分）**: AI 领域关键词匹配
  - 每个关键词：+4分
  - 标题/摘要中：额外+2分
  - 最多25分

### 质量（30分）

**不用引用数，改用**：
- 开源代码（10分）: GitHub stars > 100
- 会议等级（10分）: NeurIPS/ICML/ICLR/CVPR 等
- 作者机构（10分）: Top 机构

### 时效性（20分）

| 发布时间 | 得分 |
|---------|------|
| 3个月内 | 20分 |
| 6个月内 | 15分 |
| 1年内   | 10分 |
| 2年内   | 5分  |
| 2年以上 | 0分  |

### 过滤条件

- 总分 ≥ 60
- 相关性 ≥ 30
- **不硬过滤时间**（保留经典论文）

## 四、文件组织

### 使用稳定 ID

**物理路径**：
```
output/{project}/papers/{stable_id}/
├── paper.pdf
├── en.md
├── cn.md
├── landing.md
└── images/
```

**stable_id 优先级**：
1. `arxiv_id`（如 2301.12345）
2. `doi`（如 10.1234/abc）
3. `title_hash`（MD5前8位）

**元数据文件**：
```json
{
  "stable_id": "2301.12345",
  "title_en": "...",
  "title_cn": "...",
  "source": "arxiv"
}
```

## 五、数据结构迁移

### 项目分析输出

**旧格式**：
```json
{
  "keywords": ["keyword1", "keyword2"],
  "pain_points": [...],
  "requirements": [...]
}
```

**新格式**：
```json
{
  "ai_keywords": ["transformer", "RLHF"],
  "tech_stack": ["PyTorch", "FastAPI"],
  "pain_points": [...],
  "requirements": [...],
  "context": "..."
}
```

### 迁移清单

- [ ] `project_analyzer.py`: 输出新格式
- [ ] `main.py`: 读取 `ai_keywords`
- [ ] `memory_manager.py`: 比对 `ai_keywords`
- [ ] `score_papers.py`: 使用 `ai_keywords`
- [ ] 迁移存量记忆文件

## 六、PDF 解析策略（务实版）

### MVP 目标：80% 可用

**Phase 1（当前）**：
- ✅ 纯文本提取

**Phase 2（增强）**：
- 图片提取（不做 OCR）
- 简单表格识别
- 公式标注 `[公式]`

**不做**：
- 复杂排版重建
- 扫描版 OCR
- 完美章节识别

### 降级策略

| 场景 | 处理方式 |
|------|---------|
| 双栏排版 | 尽力提取，允许乱序 |
| 扫描版 | 标注"扫描版，提取失败" |
| 复杂表格 | 标注"表格省略" |
| 公式 | 标注 `[公式]` |

## 七、实施计划（6周）

### Phase 1: 数据源 + 评分（2周）

**目标**：
- 新增 6 个数据源
- 实现新评分算法
- 完成数据结构迁移

**任务**：
1. 新增数据源搜索
   - PMLR、ACL、CVF、JMLR、OpenReview
2. 实现正文获取
   - API 正文优先
   - PDF 降级
3. 修改评分算法
   - 质量维度（代码/会议/机构）
   - 调整权重
4. 数据结构迁移
   - 所有模块适配新格式
   - 迁移存量记忆

### Phase 2: PDF 增强 + 文件组织（2周）

**目标**：
- 图片提取
- 稳定 ID 文件组织

**任务**：
1. PDF 图片提取
   - 提取并保存为 PNG
   - 在 markdown 中引用
2. 稳定 ID 系统
   - arxiv_id/doi/hash
   - 元数据文件
3. 测试验证

### Phase 3: Agent 并行 + 可视化（2周）

**目标**：
- 搜索并行
- 文档生成并行
- 任务卡片展示

**任务**：
1. SKILL.md 重构
   - 使用 Agent 并行搜索
   - 使用 Agent 并行生成文档
2. 任务卡片集成
   - TaskCreate/TaskUpdate
3. 性能测试

## 八、验收标准

- [ ] 6个新数据源正常工作
- [ ] 正文获取成功率 > 70%
- [ ] 新评分算法准确
- [ ] AI 关键词提取准确
- [ ] 稳定 ID 系统无冲突
- [ ] PDF 图片提取成功率 > 60%
- [ ] Agent 并行正常运行
- [ ] 任务卡片正确显示

## 九、风险与应对

| 风险 | 概率 | 应对 |
|------|------|------|
| 新数据源 API 变更 | 中 | 降级到已有源 |
| 正文获取失败率高 | 中 | 仅摘要模式 |
| PDF 解析质量差 | 高 | 接受 80% 目标 |
| Agent 协调复杂 | 中 | 先串行后并行 |
