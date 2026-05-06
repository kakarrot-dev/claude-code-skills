# PM Skill 二次重构设计方案

**日期：** 2026-05-06
**前置：** [2026-03-31-pm-skill-refactor-design.md](./2026-03-31-pm-skill-refactor-design.md)
**目标：** 砍掉伪模式，引入 HTML 原型评审 + 实施文档接力机制

---

## 一、现状问题

上次重构后保留了 5 个模式（A/B/C/D/E），实际使用发现：

1. **5 个模式中 4 个是单 skill 套壳**（B/C/D/E 各自只调用一个 skill），「模式」只是别名，无协同价值
2. **A/B/C/D/E 字母编号**用户记不住，每次都要查文档
3. **8 个 skill 没出现在任何模式里**（discovery 4 个 + execution 4 个），声明了但无人调用
4. **缺失 HTML 原型评审环节**：当前 `ui-design` 产出的是文字描述，到了 `prototype` 才出代码，中间没有"可视评审"这一步
5. **缺失"开发接力棒"**：设计文档 → 代码之间没有结构化的实施文档，开发要重新解析设计

---

## 二、新架构

### 2.1 核心原则

- **4 个模式名字直观**（new / iterate / review / develop），取代 A/B/C/D/E
- **HTML 评审稿 = 唯一权威源**：每个 UI 区块下方嵌入 PRD 描述（用户故事/字段/状态/验收），不再单独写设计文档
- **产品视角与开发视角硬隔离**：模式 1/2/3 只看场景与 UX，模式 4 严格还原
- **复用 superpowers 的 brainstorming server**：基础设施直接用，prompt 自己写
- **砍掉 4 个无用 skill**（prd-generator / user-story-writer / okr-planner / sprint-planner）

### 2.2 四个模式

| 模式 | 中文 | 触发场景 | 流程 |
|---|---|---|---|
| `new` | 0→1 新功能 | 没有产品基础，从想法开始 | brainstorm（开局：用户/场景/JTBD） → html-review |
| `iterate` | 1→∞ 迭代 | 已有产品，要改/扩 | brainstorm（开局：现状 review/对比） → html-review |
| `review` | 产品验收 | 验收已开发的代码与前端 | product-review → 问题清单 → 每个问题进入 brainstorm → html-review |
| `develop` | 原型开发 | 把 HTML 评审稿落地为代码 | implementation-spec → demo-builder |

### 2.3 目录结构

```
skills/pm/
├── SKILL.md                         # 主入口：4 模式路由 + 工具直调
├── modes/
│   ├── new/SKILL.md                 # 0→1
│   ├── iterate/SKILL.md             # 1→∞
│   ├── review/SKILL.md              # 验收
│   └── develop/SKILL.md             # 开发
├── shared/
│   ├── brainstorm/SKILL.md          # 产品视角头脑风暴（复用 superpowers server）
│   ├── html-review/SKILL.md         # HTML 评审稿生成（流式纵向 + PRD 嵌入）
│   ├── implementation-spec/SKILL.md # 实施文档生成
│   └── demo-builder/SKILL.md        # demo 代码生成
├── tools/                           # 原子工具（保留，可独立调用）
│   ├── progress-report/
│   ├── competitive-analysis/
│   └── ai-architecture/
├── references/
│   ├── product-mindset.md           # 模式 1/2/3 共享：忽略技术，只看场景
│   ├── dev-mindset.md               # 模式 4 共享：严格还原 HTML 与设计
│   ├── html-review-template.md      # HTML 评审稿模板与 CSS 约定
│   ├── implementation-spec-template.md # 实施文档模板
│   └── pm-详细指南.md（保留）
└── memory/                          # 不动
```

---

## 三、四个模式详细设计

### 3.1 `new` 模式（0→1 新功能）

**触发关键词：** "做一个新功能"、"新模块"、"从零开始做"、"想做一个 X"

**流程：**

```
1. 加载项目上下文（不变）
2. 调用 shared/brainstorm（产品视角头脑风暴）
   - 开局问题集偏向 0→1 探索
   - 内部按需调用：customer-interview / assumption-testing / feature-analysis / ost-builder
3. 头脑风暴产物 → 调用 shared/html-review 生成 HTML 评审稿
4. 用户验收 HTML（浏览器查看，对话反馈）
5. 验收通过 → 落库（HTML 文件 + 结构化清单 JSON）
6. 主入口提示：「评审稿已确认，可以进入 develop 模式落地代码」
```

**0→1 头脑风暴开局问题集：**

- 这个功能解决谁的什么问题？（JTBD）
- 用户当前是怎么解决的？我们的方案为什么更好？
- 成功指标是什么？
- 主流程能不能用一句话讲清楚？
- 哪些是核心，哪些是锦上添花？

### 3.2 `iterate` 模式（1→∞ 迭代）

**触发关键词：** "改进 X"、"优化 X"、"X 现在体验不好"、"加个功能到 X"

**流程：**

```
1. 加载项目上下文 + 当前模块代码/页面
2. 调用 shared/brainstorm（产品视角）
   - 开局问题集偏向"对照现状"
   - 内部按需调用：competitive-analysis / 现状走查
3. 同 new 模式后续步骤
```

**1→∞ 头脑风暴开局问题集：**

- 当前版本的痛点是什么？用户/数据怎么说？
- 改动的边界在哪？哪些不动？
- 跟现有交互要保持一致还是要打破？
- 是迭代还是重做？

### 3.3 `review` 模式（产品验收）

**触发关键词：** "验收"、"审查这个模块"、"找问题"、"看下做得怎么样"

**流程：**

```
1. 加载项目上下文 + 当前分支
2. 调用 product-review（改造版）：
   - 走查代码 + 前端页面
   - 输出问题清单（按 P0/P1/P2 分级，含证据）
3. 用户挑选要修复的问题
4. 对每个问题：
   - 进入 shared/brainstorm（轻量版，聚焦"如何修"）
   - 产出修复方案
5. 所有修复方案合并 → 调用 shared/html-review 生成统一评审稿
6. 验收 → 进入 develop 模式
```

**关键差异：** review 模式的 brainstorm 是"针对问题的小型头脑风暴"，不需要走完整 0→1 流程。

### 3.4 `develop` 模式（原型开发）

**触发关键词：** "把这个评审稿做成代码"、"开发原型"、"落地 demo"

**流程：**

```
1. 加载 HTML 评审稿 + 结构化清单
2. 调用 shared/implementation-spec：
   - 输入：HTML 评审稿 + 结构化清单
   - 输出：实施文档（开发视角）
   - 内容：组件树、状态机、API 契约、路由表、字段定义
3. 用户验收实施文档
4. 调用 shared/demo-builder：
   - 输入：实施文档
   - 输出：可运行的 demo 代码
   - 严格还原 HTML 视觉
5. 验收 demo
```

**执行策略：** 严格遵循 dev-mindset.md（HTML 是视觉源，实施文档是结构源，不二次发挥）。

---

## 四、HTML 评审稿规范（核心产物）

### 4.1 单页结构（流式纵向）

一个模块 = 一个 HTML 文件，自上而下排列：

```
┌──────────────────────────────────────┐
│ 模块标题 + 一句话描述                  │
├──────────────────────────────────────┤
│ 概览区                                │
│  - 目标用户 / 核心场景 / 成功指标       │
├──────────────────────────────────────┤
│ 信息架构（IA）                         │
│  - 路由 / 导航 / 页面关系图             │
├──────────────────────────────────────┤
│ 页面 1：[页面名]                       │
│  ├─ UI Mock（HTML/CSS 真实呈现）        │
│  ├─ 设计意图（这屏要解决什么）          │
│  ├─ 关键交互（点击/滑动/键盘）          │
│  ├─ 字段与状态（每个元素的数据契约）    │
│  ├─ 用户故事（As a... I want... So that...）│
│  └─ 验收标准（可勾选条目）              │
├──────────────────────────────────────┤
│ 页面 2：[页面名]                       │
│  ...                                 │
├──────────────────────────────────────┤
│ 边界态汇总                            │
│  - 空状态 / 加载态 / 错误态 / 离线态    │
├──────────────────────────────────────┤
│ 结构化清单（HTML <script type="application/json">）│
│  - 给 implementation-spec 用的机读版    │
└──────────────────────────────────────┘
```

### 4.2 复用 brainstorming 的 server 但不用 frame

- 直接复用 `superpowers/skills/brainstorming/scripts/start-server.sh`
- HTML 评审稿写完整文档（`<!DOCTYPE html>` 开头），不走 frame 模板
- 原因：流式纵向布局需要全自定义 CSS，frame 的"选项卡片"样式不适用

### 4.3 结构化清单格式

每份 HTML 评审稿底部嵌入：

```html
<script type="application/json" id="pm-spec">
{
  "module": "user-onboarding",
  "version": "1.0",
  "pages": [
    {
      "id": "welcome",
      "name": "欢迎页",
      "route": "/onboarding/welcome",
      "components": ["Hero", "CTAButton", "SkipLink"],
      "states": ["initial"],
      "fields": [],
      "actions": [
        {"id": "next", "type": "navigation", "target": "/onboarding/profile"},
        {"id": "skip", "type": "navigation", "target": "/dashboard"}
      ],
      "user_story": "...",
      "acceptance": ["显示欢迎语", "CTA 可点击", "Skip 直达 dashboard"]
    }
  ],
  "edge_cases": [...]
}
</script>
```

implementation-spec 直接读这段 JSON，不再二次解析 HTML。

### 4.4 文件组织

```
项目根/
├── .superpowers/brainstorm/<sessionId>/    # 头脑风暴中间产物（gitignore）
└── docs/pm/
    ├── YYYY-MM-DD-<module>-review.html     # HTML 评审稿（入仓）
    └── YYYY-MM-DD-<module>-spec.md         # 实施文档（入仓）
```

**统一放在项目根的 `docs/pm/` 下，扁平结构，不分子目录。** 文件名后缀（`-review.html` / `-spec.md`）已能区分用途。

---

## 五、实施文档规范

### 5.1 模板结构

```markdown
# 实施文档：<模块名>

## 1. 模块概览
- 路由根路径
- 主要页面清单
- 依赖

## 2. 组件树
（每个页面的组件嵌套关系）

## 3. 状态管理
- 全局状态字段
- 每个页面的局部状态
- 状态机（如有）

## 4. API 契约
- 接口列表（method / path / 请求体 / 响应体）
- 错误码

## 5. 路由表
- 路径 → 组件 映射
- 守卫与重定向

## 6. 字段定义
- 数据模型（类型/校验/默认值）

## 7. 边界态实现
- 空/加载/错误/离线 的具体实现指引

## 8. 视觉对照表
- HTML 评审稿中的视觉 → demo 代码的实现要点
```

### 5.2 落库

```
项目根/docs/pm/
└── YYYY-MM-DD-<module>-spec.md
```

跟 HTML 评审稿同目录，方便对照查阅。

---

## 六、旧 Skill 迁移表

| 旧 Skill | 新位置 / 处置 | 备注 |
|---|---|---|
| `customer-interview` | 整合进 `shared/brainstorm` | 0→1 模式开局可调 |
| `assumption-testing` | 整合进 `shared/brainstorm` | 同上 |
| `feature-analysis` | 整合进 `shared/brainstorm` | 同上 |
| `ost-builder` | 整合进 `shared/brainstorm` | 同上 |
| `prd-generator` | **删除** | HTML 评审稿已含 PRD |
| `user-story-writer` | **删除** | 并入 brainstorm 产出 |
| `okr-planner` | **删除** | 跟流程无关，未使用 |
| `sprint-planner` | **删除** | 跟流程无关，未使用 |
| `requirements`（design/） | **融进 brainstorm**，不再独立 | 角色合并 |
| `ui-design`（design/） | 改造为 `shared/html-review` | 升级核心 |
| `prototype`（design/） | 拆为 `shared/implementation-spec` + `shared/demo-builder` | 拆分 |
| `ai-architecture`（design/） | 移到 `tools/ai-architecture/` | 保留独立调用 |
| `product-review`（analysis/） | 改造为 `modes/review` 引擎 | 流程重构 |
| `progress-report`（analysis/） | 移到 `tools/progress-report/` | 保留独立调用 |
| `competitive-analysis`（analysis/） | 移到 `tools/competitive-analysis/` | 保留独立调用 |

---

## 七、主入口路由策略

主入口（`pm/SKILL.md`）只做 3 件事：

### 7.1 项目识别（不变）

读取 `memory/projects/{项目名}/config.md`，加载项目上下文。

### 7.2 意图 → 路由

```
用户说 → 主入口判断 → 路由到模式或工具

意图模式：
- "新功能/新模块/从零做"             → modes/new
- "改进/优化/迭代/扩展"               → modes/iterate
- "审查/验收/找问题/检查质量"          → modes/review
- "把评审稿做成代码/开发原型"          → modes/develop

意图工具（直接调用，不走模式）：
- "出日报/进度报告"                   → tools/progress-report
- "竞品分析"                          → tools/competitive-analysis
- "AI 架构设计/RAG/Agent 架构"        → tools/ai-architecture
```

### 7.3 验收机制（不变）

每个阶段产出后展示验收卡，等待用户回复"通过 / 返工 / 修改"。

---

## 八、共享执行策略

### 8.1 product-mindset.md（模式 1/2/3 共享）

```markdown
# 产品视角执行约束

**铁律：忽略技术实现，只看需求与体验。**

允许讨论：
- 用户场景、JTBD
- 信息架构、页面流转
- UI 布局、视觉层级
- 交互细节、微动效
- 边界态、错误态
- 验收标准

禁止讨论（如果用户带入，礼貌引导回主线）：
- 数据库选型、表结构
- 接口实现、性能优化
- 前端框架、组件库选型
- 部署、CI/CD
- 代码质量、测试覆盖率

如果用户坚持讨论技术，提示："这部分留到 develop 模式，现在先把场景和 UI 锁死。"
```

### 8.2 dev-mindset.md（模式 4 共享）

```markdown
# 开发视角执行约束

**铁律：HTML 评审稿是视觉源，实施文档是结构源，不二次发挥。**

工作流：
1. 读取 HTML 评审稿 → 提取结构化清单 JSON
2. 读取实施文档 → 提取组件树/API/状态
3. 实现时严格还原：
   - 视觉：与 HTML 评审稿像素级接近
   - 组件结构：按实施文档的组件树
   - 状态：按实施文档的状态定义
   - API：按实施文档的契约 mock 或对接

允许的判断空间：
- 选用什么前端框架（如未指定）
- 第三方库的具体版本
- 文件组织方式

禁止的发挥：
- 改 UI 布局
- 改交互流程
- 增删字段
- 改变状态机

如果发现 HTML 或实施文档有问题，回到对应阶段返工，不在 develop 模式擅自改。
```

---

## 九、实施计划

### 阶段 1：基础设施（半天）

1. 创建新目录结构 `modes/`、`shared/`、`tools/`
2. 编写 `references/product-mindset.md`、`dev-mindset.md`、`html-review-template.md`、`implementation-spec-template.md`
3. 验证：跑 `make validate` 通过

### 阶段 2：核心流转（1 天）

1. 实现 `shared/brainstorm/SKILL.md`（复用 superpowers server，写产品视角 prompt）
2. 实现 `shared/html-review/SKILL.md`（产出流式纵向 HTML + 结构化清单）
3. 实现 `shared/implementation-spec/SKILL.md`
4. 实现 `shared/demo-builder/SKILL.md`
5. 验证：用一个真实模块走通 brainstorm → html-review

### 阶段 3：4 模式整合（半天）

1. 实现 `modes/new/SKILL.md`、`modes/iterate/SKILL.md`、`modes/review/SKILL.md`、`modes/develop/SKILL.md`
2. 改写 `pm/SKILL.md` 主入口（4 模式路由 + 工具直调）
3. 验证：4 模式触发关键词都能正确路由

### 阶段 4：迁移与清理（半天）

1. 把 `progress-report` / `competitive-analysis` / `ai-architecture` 移到 `tools/`
2. 把 `customer-interview` / `assumption-testing` / `feature-analysis` / `ost-builder` 整合进 `brainstorm/references/`
3. 删除 `prd-generator` / `user-story-writer` / `okr-planner` / `sprint-planner`
4. 删除 `discovery/` / `execution/` / `design/requirements/` / `design/ui-design/` / `design/prototype/` 旧目录
5. 改造 `analysis/product-review` → `modes/review/`
6. 更新 `pm/skill.json`、`README.md`、`MEMORY.md` 索引
7. 跑 `make link` + `make validate`

### 阶段 5：端到端验证（半天）

1. 找一个真实项目（whale-flow / lnct-web 之一）
2. 跑通 `new`/`iterate` 任一模式 → 出 HTML 评审稿
3. 跑通 `develop` 模式 → 出实施文档 + demo 代码
4. 跑 `review` 模式 → 出问题清单
5. 在 `memory/projects/<项目>/lessons.md` 记录踩坑

**总计：约 3 天**

---

## 十、风险与回滚

### 风险

1. **brainstorming server 路径耦合**：若 superpowers plugin 升级路径变更，pm 失效
   - 缓解：在 `shared/brainstorm/SKILL.md` 里写明探测逻辑，先找 superpowers，找不到则报错指引
2. **HTML 评审稿过长**：单模块包含多页时，HTML 可能上千行
   - 缓解：流式纵向支持锚点导航，浏览器侧加 sticky 目录
3. **实施文档过详细 vs 过简略**：太详细等于写代码，太简略 develop 还是要猜
   - 缓解：模板里明确"什么必须写、什么不写"

### 回滚

- 重构在 `feat/pm-redesign-v2` 分支进行，不动 `main`
- 完成后通过 PR 合入，PR 描述附"如需回滚 → revert 此 commit"
- `memory/` 目录全程不动，回滚不影响项目记忆

---

## 附录 A：术语对照

| 旧术语 | 新术语 |
|---|---|
| 模式 A/B/C/D/E | new / iterate / review / develop |
| 设计文档 | HTML 评审稿（嵌 PRD） |
| ui-design 产物 | HTML 评审稿 |
| prototype 产物 | demo 代码（前置实施文档） |

## 附录 B：未决但暂不处理

- `tools/` 下三个工具的 SKILL.md 是否需要重写描述以更明确"独立调用"边界 → 阶段 4 顺手优化
- 是否给 HTML 评审稿增加"批注"功能（团队评审用） → 暂不做，YAGNI
- 是否做 `develop` 模式的"增量更新"支持（已有代码上加新功能） → 阶段 5 验证后再说
