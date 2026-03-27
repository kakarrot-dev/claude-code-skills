# Skillsets 仓库工程化重构计划

**制定日期**: 2026-03-27
**目标**: 标准工程化、能力原子化、结构合理化、运行效率化

---

## 一、重构原则

### 1.1 能力原子化
- **单一职责**: 每个 skill 只做一件事，做好一件事
- **可组合性**: 通过子 skill 实现复杂流程，主入口负责路由
- **可复用性**: 提取共性能力为独立模块，避免重复实现

### 1.2 结构合理化
- **分层清晰**: SKILL.md (核心流程) → references/ (详细文档) → scripts/ (可执行代码)
- **渐进加载**: 遵循官方三层加载机制（metadata → body → resources）
- **文件大小**: SKILL.md 控制在 500 行以内，超出部分拆分到 references/

### 1.3 运行效率化
- **脚本化**: 重复性、确定性任务用 Python 脚本而非 AI 生成
- **并行化**: 独立任务使用 Agent Team 并行执行
- **缓存机制**: 避免重复计算和 API 调用

---

## 二、当前问题诊断

### 2.1 文件大小问题
| Skill | 行数 | 状态 | 问题 |
|-------|------|------|------|
| skill-creator | 485 | ⚠️ | 接近上限，官方版本 |
| daily-report | 464 | ⚠️ | 接近上限，需拆分 |
| douyin-content-analyzer | 410 | ⚠️ | 超大，无 references |
| xiaohongshu-replicator | 369 | ⚠️ | 超大，无 references |
| obsidian-knowledge-writer | 320 | ⚠️ | 较大，无 references |
| obsidian-markdown-formatter | 299 | ✅ | 可接受 |
| video-prompt-generator | 293 | ✅ | 可接受 |
| demo-doc-generator | 278 | ✅ | 可接受 |

### 2.2 结构问题
- **缺少 references/**: 8 个 skills 没有使用 references 目录
- **缺少 scripts/**: 9 个 skills 没有使用 scripts 目录
- **重复逻辑**: 多个 skills 重复实现相似功能（API 调用、文件处理、格式转换）

### 2.3 能力重复问题
| 重复能力 | 涉及 Skills | 建议 |
|---------|------------|------|
| Poe API 图片生成 | xiaohongshu-replicator, image-prompt-generator | 提取为共享脚本 |
| Whisper 音频转录 | douyin-content-analyzer | 提取为独立 skill |
| Obsidian 文档生成 | obsidian-knowledge-writer, obsidian-markdown-formatter | 统一格式规范 |
| Git 提交分析 | daily-report | 提取为独立能力 |
| 文件格式检测 | 多个 | 提取为工具函数 |

---

## 三、重构路线图

### Phase 1: 基础设施建设（Week 1-2）

#### 1.1 创建共享工具库
```
skills/
├── _shared/                    # 新增：共享工具库
│   ├── scripts/
│   │   ├── poe_api.py         # Poe API 封装
│   │   ├── whisper_api.py     # Whisper 转录封装
│   │   ├── git_analyzer.py    # Git 提交分析
│   │   ├── file_utils.py      # 文件格式检测、路径处理
│   │   └── obsidian_utils.py  # Obsidian 文档工具
│   └── references/
│       ├── api-standards.md   # API 调用规范
│       ├── error-handling.md  # 错误处理模式
│       └── output-formats.md  # 输出格式规范
```

#### 1.2 制定工程规范
- 创建 `docs/standards/skill-structure-guide.md`
- 创建 `docs/standards/naming-conventions.md`
- 创建 `docs/standards/testing-guide.md`

### Phase 2: 大型 Skills 重构（Week 3-5）

#### 2.1 daily-report (464 行 → <300 行)
**拆分方案**:
```
daily-report/
├── SKILL.md                    # 核心流程 + 路由逻辑
├── references/
│   ├── cursor-mechanism.md    # 游标机制详解
│   ├── report-formats.md      # 四份文档格式规范
│   ├── git-analysis-guide.md  # Git 分析方法论
│   └── project-config.md      # 项目配置说明
└── scripts/
    ├── parse_commits.py       # 提交记录解析
    ├── generate_report.py     # 报告生成
    └── cursor_manager.py      # 游标管理
```

**预期收益**:
- SKILL.md 从 464 行降至 ~250 行
- 提高可维护性和可测试性
- 脚本可被其他 skills 复用

#### 2.2 douyin-content-analyzer (410 行 → <250 行)
**拆分方案**:
```
douyin-content-analyzer/
├── SKILL.md                    # 核心流程
├── references/
│   ├── whisper-config.md      # Whisper 配置详解
│   ├── video-formats.md       # 支持的视频格式
│   └── output-templates.md    # 输出模板
└── scripts/
    ├── extract_audio.py       # 音频提取（ffmpeg）
    ├── transcribe.py          # 调用 Whisper API
    └── generate_doc.py        # 生成知识库文档
```

**能力原子化**:
- 考虑将 Whisper 转录能力提取为独立 skill: `audio-transcriber`
- 其他需要音频转录的场景可复用

#### 2.3 xiaohongshu-replicator (369 行 → <300 行)
**拆分方案**:
```
xiaohongshu-replicator/
├── SKILL.md                    # 主流程协调
├── references/
│   ├── budget-system.md       # 预算体系详解
│   ├── brand-whitelist.md     # 品牌白名单
│   ├── style-guide.md         # 风格指南
│   └── prompt-templates.md    # 提示词模板库
└── scripts/
    ├── generate_image.py      # 图片生成（复用 _shared）
    ├── generate_cover.py      # 封面合成
    └── scene_analyzer.py      # 场景分析
```

**依赖优化**:
- 图片生成逻辑迁移到 `_shared/scripts/poe_api.py`
- 减少重复代码

#### 2.4 obsidian-knowledge-writer (320 行 → <250 行)
**拆分方案**:
```
obsidian-knowledge-writer/
├── SKILL.md                    # 核心流程
├── references/
│   ├── document-structure.md  # 文档结构规范
│   ├── classification.md      # 分类体系
│   └── indexing-rules.md      # 索引规则
└── scripts/
    ├── analyze_content.py     # 内容分析
    ├── generate_frontmatter.py # YAML 生成
    └── create_index.py        # 索引更新
```

### Phase 3: 中型 Skills 优化（Week 6-7）

#### 3.1 obsidian-markdown-formatter (299 行)
- 添加 `references/formatting-rules.md`
- 提取格式化逻辑到 `scripts/format_markdown.py`

#### 3.2 video-prompt-generator (293 行)
- 添加 `references/platform-specs.md`（各平台规格）
- 添加 `references/motion-physics.md`（运动物理库）

#### 3.3 demo-doc-generator (278 行)
- 添加 `references/screenshot-strategy.md`
- 优化 `capture/scripts/` 结构

### Phase 4: 能力原子化（Week 8-9）

#### 4.1 提取独立 Skills

**新 Skill: audio-transcriber**
```yaml
---
name: audio-transcriber
description: 使用 Whisper API 转录音频文件为文本，支持多语言和时间戳。当需要音频转文字、视频字幕提取、会议记录转录时使用。
---
```
- 从 `douyin-content-analyzer` 提取
- 可被其他 skills 调用

**新 Skill: git-commit-analyzer**
```yaml
---
name: git-commit-analyzer
description: 分析 Git 提交记录，提取代码变更、作者统计、时间线分析。当需要生成代码报告、分析开发进度、追踪功能迭代时使用。
---
```
- 从 `daily-report` 提取
- 通用化 Git 分析能力

**新 Skill: image-generator**
```yaml
---
name: image-generator
description: 统一的 AI 图片生成接口，支持 Poe/Gemini/DALL-E 等多平台。当需要生成图片、批量生图、或调用图片 API 时使用。
---
```
- 整合 `xiaohongshu-replicator` 和 `image-prompt-generator` 的生图逻辑
- 提供统一接口

#### 4.2 子 Skill 拆分

**xiaohongshu-replicator 子 skills**:
- `xiaohongshu-replicator:plan` - 选题策划
- `xiaohongshu-replicator:copy` - 文案生成
- `xiaohongshu-replicator:generate` - 批量生图
- `xiaohongshu-replicator:review` - 审核选图
- `xiaohongshu-replicator:cover` - 封面合成

**daily-report 子 skills**:
- `daily-report:daily` - 日报生成
- `daily-report:docs` - 文档变更
- `daily-report:version` - 版本变更
- `daily-report:feature` - 功能迭代

### Phase 5: 运行效率优化（Week 10-11）

#### 5.1 脚本化改造
| Skill | 脚本化任务 | 预期提升 |
|-------|-----------|---------|
| xiaohongshu-replicator | 图片生成、封面合成 | 减少 50% token 消耗 |
| douyin-content-analyzer | 音频提取、转录 | 减少 70% 执行时间 |
| daily-report | Git 解析、报告生成 | 减少 60% token 消耗 |
| obsidian-knowledge-writer | Frontmatter 生成 | 减少 30% token 消耗 |

#### 5.2 并行化改造
- **xiaohongshu-replicator**: 6 张图片生成改为并行（Agent Team）
- **daily-report**: 4 份文档生成改为并行
- **style-dna-builder**: 批量图片分析改为并行

#### 5.3 缓存机制
```python
# _shared/scripts/cache_manager.py
class CacheManager:
    """统一的缓存管理"""
    def get_or_compute(key, compute_fn, ttl=3600):
        # 检查缓存
        # 未命中则计算并缓存
        pass
```

应用场景:
- API 响应缓存（Whisper、Poe）
- Git 提交记录缓存
- 图片分析结果缓存

---

## 四、重构优先级

### P0 - 立即执行（Week 1-2）
1. 创建 `_shared/` 工具库
2. 制定工程规范文档
3. 重构 `daily-report`（最接近 500 行上限）

### P1 - 高优先级（Week 3-5）
1. 重构 `douyin-content-analyzer`
2. 重构 `xiaohongshu-replicator`
3. 重构 `obsidian-knowledge-writer`

### P2 - 中优先级（Week 6-9）
1. 优化中型 skills（3 个）
2. 提取独立 skills（3 个新 skill）
3. 拆分子 skills

### P3 - 低优先级（Week 10-11）
1. 运行效率优化
2. 缓存机制实现
3. 性能测试和调优

---

## 五、重构检查清单

### 5.1 每个 Skill 必须满足
- [ ] SKILL.md < 500 行
- [ ] frontmatter 包含 name + description + 触发条件
- [ ] 超过 200 行的详细说明移到 references/
- [ ] 重复性脚本逻辑提取到 scripts/
- [ ] 通过 `make validate` 校验
- [ ] 在 Claude Code 中实测通过

### 5.2 共享能力必须满足
- [ ] 有清晰的 API 文档
- [ ] 有错误处理和重试机制
- [ ] 有使用示例
- [ ] 有单元测试（如果可能）

### 5.3 性能优化必须满足
- [ ] 确定性任务使用脚本而非 AI
- [ ] 独立任务支持并行执行
- [ ] 重复计算有缓存机制
- [ ] API 调用有速率限制保护

---

## 六、风险评估

### 6.1 技术风险
| 风险 | 影响 | 缓解措施 |
|------|------|---------|
| 重构破坏现有功能 | 高 | 每个 skill 重构后立即测试 |
| 共享库引入依赖问题 | 中 | 保持向后兼容，渐进式迁移 |
| 并行化引入竞态条件 | 中 | 明确文件归属，避免冲突 |

### 6.2 时间风险
- **预计总工时**: 11 周（兼职）
- **关键路径**: Phase 1 → Phase 2 → Phase 4
- **缓冲时间**: 每个 Phase 预留 20% buffer

### 6.3 回滚策略
- 每个 Phase 完成后打 Git tag
- 保留原始版本在 `legacy/` 分支
- 重构失败可快速回滚

---

## 七、成功指标

### 7.1 结构指标
- ✅ 所有 SKILL.md < 500 行
- ✅ 80% 的 skills 使用 references/
- ✅ 60% 的 skills 使用 scripts/
- ✅ 共享代码复用率 > 50%

### 7.2 性能指标
- ✅ Token 消耗降低 40%
- ✅ 执行时间降低 30%
- ✅ API 调用次数降低 50%

### 7.3 质量指标
- ✅ 所有 skills 通过 `make validate`
- ✅ 所有 skills 有实测用例
- ✅ 关键脚本有单元测试

---

## 八、下一步行动

### 立即执行（本周）
1. 创建 `_shared/` 目录结构
2. 编写 `docs/standards/skill-structure-guide.md`
3. 开始重构 `daily-report`

### 本月目标
- 完成 Phase 1（基础设施）
- 完成 Phase 2 中的 2 个大型 skills

### 季度目标
- 完成所有 Phase
- 发布 v2.0 版本
- 更新 README 和文档

---

**制定人**: Claude
**审核人**: 待定
**最后更新**: 2026-03-27
