# Demo Doc Generator — 设计文档

> 前端 Demo → 截图 → 产品文档 + 用户操作说明

## 一、概述

通用型 Claude Code Skill，可对任何本地前端页面（localhost）进行自动探测、分层截图，并基于截图生成两类文档：

- **产品文档**：面向产品/开发/设计/测试团队，包含功能说明、交互规格、业务流程图、数据流转图
- **用户操作说明**：面向终端用户，Step by Step 图文引导

核心思想：**截图只做一次，文档各取所需**。

## 二、技术选型

| 项目 | 选择 | 说明 |
|------|------|------|
| 截图工具 | Playwright (Python) | pip install，支持交互模拟、多视口 |
| Skill 架构 | 主入口 + 3 个子 skill | 与 xiaohongshu-replicator 模式一致 |
| 文档输出 | 项目 docs/ 目录 | product-spec.md + user-guide.md |
| 截图输出 | 项目 screenshots/ 目录 | 分层存放 |
| 文档语言 | 中文 | |

## 三、目录结构

```
demo-doc-generator/
├── skill.json                     # 主入口配置
├── SKILL.md                       # 主入口：意图识别 + 编排协调
├── capture/                       # 子 skill ①：探测 & 截图
│   ├── skill.json
│   ├── SKILL.md                   # 截图策略 prompt
│   └── scripts/
│       ├── capture.py             # Playwright 核心脚本
│       └── requirements.txt       # playwright 依赖
├── product-spec/                  # 子 skill ②：产品文档
│   ├── skill.json
│   └── SKILL.md                   # 文档生成 prompt
├── user-guide/                    # 子 skill ③：用户操作说明
│   ├── skill.json
│   └── SKILL.md                   # 文档生成 prompt
└── setup.sh                       # 一键安装 playwright + 浏览器
```

## 四、执行流程

```
用户调用 /demo-doc-generator [URL]
  │
  ▼
阶段 0：页面探测 & 模块发现
  · Playwright 加载页面，提取 DOM 结构
  · Claude 分析，识别页面上的各模块/区域
  · AskUserQuestion 卡片列出模块供用户选择（支持多选）
  │
  ▼
阶段 1：截图计划 & 执行（Skill ①）
  · Claude 分析选中模块的可交互元素
  · 分组归类、优先级判断、流程识别、去重
  · 输出截图计划 JSON，用户确认后执行
  · Playwright 分层截图：overview → elements → interactions → flows
  · 输出 manifest.json
  │
  ▼
阶段 2：产品文档生成（Skill ②）
  · 读取 manifest.json + 截图
  · 生成 docs/product-spec.md
  │
  ▼
阶段 3：用户指南生成（Skill ③）
  · 读取同一份 manifest.json + 截图
  · 生成 docs/user-guide.md
```

### 确认节点

1. **模块选择确认**：展示发现的模块列表，用户选择要处理的模块
2. **截图计划确认**：展示截图计划摘要，用户确认后执行
3. **截图结果确认**：展示 manifest 摘要，用户确认后进入文档生成

## 五、Skill ① 探测 & 截图

### 职责

访问本地页面 → 识别所有可交互元素 → 智能分析 → 分层截图 → 输出结构化清单

### 两步配合机制

**步骤 1：Claude 分析页面（智能层）**

- Playwright 脚本加载页面，提取 DOM 结构（选择器、文案、类型、位置）
- Claude 读取分析结果，做出判断：
  - 按模块/区域分组
  - 优先级排序（主要操作 > 导航切换 > 表单 > 辅助操作）
  - 识别业务流程
  - 去重（列表中重复元素只保留一个代表）
- 输出截图计划 JSON

**步骤 2：Playwright 执行截图（执行层）**

- 按截图计划批量执行
- 分四层：overview → elements → interactions → flows
- 交互截图：模拟 hover/click/focus，截取前后状态
- 流程截图：按步骤序列执行并截图

### 截图分层

```
screenshots/
├── overview/              全局截图（长截图、模块区域截图、标注版）
├── elements/              元素截图（高亮标注、各状态截图）
├── interactions/          交互前后对比截图
├── flows/                 流程串联截图（按步骤编号）
│   └── flow-xxx/
│       ├── step-01-xxx.png
│       └── step-02-xxx.png
└── manifest.json          结构化截图清单
```

### manifest.json 内容

对每个可交互元素：
- 元素基本信息（文案、类型、位置）
- 关联截图文件路径
- 交互类型（点击/输入/切换/导航/展开）
- 交互结果描述
- 所属业务流程

对每个业务流程：
- 流程名称
- 步骤序列（每步关联元素和截图）
- 起止条件

### capture.py 参数

- `--url`：目标页面 URL
- `--plan`：截图计划 JSON 文件路径
- `--output`：输出目录（默认 `./screenshots`）
- `--viewport`：视口尺寸（默认 1440x900）

## 六、Skill ② 产品文档

### 读者

产品经理、设计师、前端开发、测试

### 文档结构

```
docs/product-spec.md

一、模块概述
   · 模块定位与价值
   · 全局截图（标注版）
   · 功能清单

二、页面结构
   · 布局分区图
   · 各区域说明表格
   · 响应式说明

三、功能说明（核心）
   · 按模块分组
   · 每个功能元素：用途、触发/禁用条件、交互效果、边界情况
   · 配截图对比

四、业务流程（Mermaid flowchart）
   · 每个关键流程画流程图
   · 分步截图 + 文字说明
   · 正常路径 vs 异常路径

五、数据流转（Mermaid sequence diagram）
   · 用户操作 → 系统响应
   · 模块间数据传递

六、状态流转（Mermaid stateDiagram）
   · 状态枚举
   · 切换条件 + 对应截图
```

### 硬性规则

- 全文自然语言描述，**禁止出现任何技术代码**（CSS、API、选择器等）
- 用业务语言沟通，面向产品/开发/设计/测试可读
- Mermaid 图用于流程可视化（不算代码）
- 截图用相对路径引用

## 七、Skill ③ 用户操作说明

### 读者

终端用户、客服人员、培训讲师

### 文档结构

```
docs/user-guide.md

一、快速开始
   · 功能价值（场景化描述）
   · 全局页面截图（干净版）
   · 30 秒上手指引

二、功能导航
   · 各区域简明说明
   · 配截图 + 指引标注

三、操作指南（核心）
   · 按任务组织（"如何xxx"）
   · 每个任务 Step 1 → Step N
   · 每步配截图 + 口语化描述

四、常见问题 FAQ
   · Q&A 格式
   · 配截图辅助

五、注意事项
   · 使用小贴士
   · 注意事项
   · 操作禁忌
```

### 硬性规则

- 全文口语化自然语言，**零代码、零技术术语**
- **禁止暴露**核心竞争力：技术实现、算法逻辑、架构信息
- 按"任务"组织（用户想做什么），不按"功能"组织
- 截图用相对路径引用

## 八、主入口编排

### 调用方式

```
/demo-doc-generator                          → 交互式询问 URL
/demo-doc-generator http://localhost:3000    → 直接开始
```

### 意图判断

| 条件 | 行为 |
|------|------|
| 有 URL，无已有截图 | 全流程：探测 → 选模块 → 截图 → 文档 |
| 有 URL，已有截图 | 询问是否重新截图，或直接生成文档 |
| 无 URL，有截图 | 跳过截图，直接生成文档 |
| 无 URL，无截图 | 提示需要提供 URL |

### 增量更新

- 检测已有 manifest.json，diff 对比发现变化
- 只对新增/变化部分重新截图
- 在已有文档中追加/更新内容

## 九、截图复用策略

同一批截图在两份文档中的不同用法：

| 截图类型 | 产品文档用法 | 用户指南用法 |
|----------|-------------|-------------|
| overview/ | 页面结构说明、布局分区 | 快速开始、功能导航 |
| elements/ | 交互规格说明 | 操作步骤单步配图 |
| interactions/ | 交互前后对比规格 | "点击后你会看到..." |
| flows/ | 业务流程图 + 步骤说明 | Step by Step 操作指南 |
