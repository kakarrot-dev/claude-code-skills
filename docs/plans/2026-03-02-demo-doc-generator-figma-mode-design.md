# Demo-Doc-Generator Figma 模式设计方案

## 概述

为 demo-doc-generator 新增 Figma 设计稿输入模式，支持从 Figma 文件或本地设计图生成产品文档和用户指南。解决"设计稿改了样式布局后需要快速更新文档"的问题。

### 核心目标

1. 支持 Figma MCP Server 直接读取设计稿结构化数据
2. 支持本地 PNG/JPG 设计图作为降级方案
3. 支持增量更新——设计稿变更后只更新变化部分
4. 复用现有 product-spec 和 user-guide 文档生成逻辑

## 一、整体架构

新增 `figma-capture` 子 skill，与现有 `capture` 平级：

```
demo-doc-generator/
├── SKILL.md                    [主入口] 增加 Figma 模式路由
├── capture/                    [现有] localhost Playwright 模式，不动
├── figma-capture/              [新增] Figma 设计稿模式
│   ├── skill.json
│   └── SKILL.md
├── product-spec/               [现有] 复用，小幅适配
└── user-guide/                 [现有] 复用，小幅适配
```

### 主入口路由逻辑

```
用户输入 → 判断输入类型：
  ├── Figma URL（含 figma.com）→ figma-capture
  ├── 本地图片文件夹路径        → figma-capture（图片模式）
  └── localhost URL             → capture（现有流程）
       ↓
  manifest.json（统一格式）
       ↓
  product-spec → 产品文档
  user-guide   → 用户指南
```

## 二、figma-capture 工作流

### 路径 1：Figma MCP 模式

```
用户提供 Figma URL
    ↓
Phase A：结构探测
    调用 get_metadata → 获取文件节点树（页面/Frame/组件层级）
    调用 get_design_context → 逐个 Frame 获取详细属性
        · 组件类型（Button/Input/Select/Nav/...）
        · Auto Layout 约束（布局方向、间距、对齐）
        · 文本内容
        · Design Token（颜色、字体、圆角）
        · Variant 信息（状态变体）
    ↓ 输出 discovery.json

Phase B：智能分析（Claude）
    读取 discovery.json，执行：
    · 模块发现：按 Frame 层级推断页面分区（header/nav/main/footer）
    · 元素分组：按组件类型分类（交互元素/展示元素/导航元素）
    · 表单推断：从 Input 组件属性推断 inputMeta（label/required/类型）
    · 业务流程：从 Frame 顺序和命名推断页面间流程
    ↓ 输出 plan.json

Phase C：截图获取
    调用 get_screenshot → 按 plan.json 逐个导出 Frame/组件截图
    保存到 screenshots/ 目录
    ↓ 输出 manifest.json
```

### 路径 2：本地图片模式（降级）

```
用户提供本地图片文件夹
    ↓
Phase A：图片扫描
    Glob 扫描文件夹内所有 PNG/JPG
    按文件名排序（期望用户命名如 01-首页.png, 02-登录.png）
    ↓ 图片清单

Phase B：视觉分析（Claude）
    逐张读取图片，AI 识别：
    · 页面分区和布局结构
    · UI 元素类型（按钮/输入框/导航/卡片...）
    · 文本内容 OCR
    · 从标签文字推断 inputMeta
    · 从页面间关系推断业务流程
    ↓ 输出 discovery.json → plan.json

Phase C：截图组织
    直接复制/裁剪本地图片作为截图
    ↓ 输出 manifest.json
```

### 两条路径精度对比

| 维度 | MCP 模式 | 本地图片模式 |
|------|---------|------------|
| 页面结构 | 精确（节点树） | 推断（视觉分析） |
| 组件类型 | 精确（组件属性） | 推断（外观识别） |
| 文本内容 | 精确（文本节点） | OCR（可能有误差） |
| inputMeta | 从组件属性推断，较准 | 从标签文字猜测，精度低 |
| 布局关系 | 精确（Auto Layout） | 推断（位置关系） |
| 截图质量 | Figma 原生导出，高清 | 取决于用户提供的图片 |

## 三、discovery.json 扩展

现有结构面向 DOM 元素（selector/interactionType），扩展支持 Figma 节点。核心思路：新增 Figma 专有字段，保留与 capture 模式的兼容性。

```jsonc
{
  // 来源标识（新增）
  "source": "figma",              // "localhost" | "figma" | "local-images"
  "figmaFileKey": "abc123",       // Figma 文件 key（仅 figma 模式）
  "figmaFileName": "电商后台 v2.1",

  // 页面信息（复用现有字段）
  "title": "电商后台管理系统",
  "url": "https://www.figma.com/design/abc123/...",
  "viewport": "1440x900",

  // 页面列表（新增，Figma 一个文件可能有多个页面）
  "pages": [
    {
      "pageId": "0:1",
      "pageName": "首页",
      "frames": ["1:23", "1:45", "1:67"]
    }
  ],

  // 元素列表（扩展现有结构）
  "elements": [
    {
      // 通用字段（两种模式共享）
      "name": "登录按钮",
      "text": "立即登录",
      "interactionType": "click",
      "region": "main",

      // Figma 专有字段（localhost 模式下为 null）
      "nodeId": "1:234",
      "nodePath": "登录页/表单区/登录按钮",
      "componentName": "Button/Primary",
      "variants": {
        "state": ["default", "hover", "disabled"],
        "size": ["medium"]
      },

      // localhost 专有字段（Figma 模式下为 null）
      "selector": null,
      "tag": null,

      // 共享字段
      "inputMeta": null
    },
    {
      "name": "用户名输入框",
      "text": "",
      "interactionType": "input",
      "region": "main",
      "nodeId": "1:235",
      "nodePath": "登录页/表单区/用户名输入框",
      "componentName": "Input/Text",
      "variants": { "state": ["default", "focus", "error"] },
      "selector": null,
      "tag": null,
      "inputMeta": {
        "inputType": "text",
        "label": "用户名",
        "required": true,
        "fieldCategory": "username",
        "maxlength": null,
        "pattern": null,
        "confidence": "inferred"   // "exact"=HTML精确提取 | "inferred"=设计稿推断
      }
    }
  ],

  "stats": { }
}
```

### 关键设计决策

1. **`source` 字段**：让下游知道数据来源，对 `confidence: "inferred"` 的字段可标注"⚠️ 推测"
2. **`nodeId` 替代 `selector`**：Figma 用节点 ID 定位，localhost 用 CSS 选择器，互不干扰
3. **`confidence` 字段**：区分精确提取和推断数据，文档生成时区别对待
4. **`pages` 数组**：Figma 文件天然支持多页面，对应 localhost 的多 URL 模式

## 四、manifest.json 扩展与增量更新

### manifest.json 扩展

```jsonc
{
  // 元信息（扩展）
  "source": "figma",
  "url": "https://www.figma.com/design/abc123/...",
  "figmaFileKey": "abc123",
  "figmaVersion": "2026-03-02T14:30:00Z",
  "pageName": "登录页",
  "viewport": "1440x900",
  "capturedAt": "2026-03-02 15:00:00",

  // 版本追踪（新增）
  "version": 2,
  "previousManifest": "./manifest.v1.json",

  "entries": [
    {
      "category": "overview",
      "name": "page-overview",
      "region": "full",
      "screenshots": [
        { "name": "full", "path": "overview/login-full.png" }
      ],
      "nodeId": "1:23",
      "nodePath": "登录页",
      "changeType": null     // null=首次 | "added" | "modified" | "unchanged" | "removed"
    },
    {
      "category": "elements",
      "name": "用户名输入框",
      "interactionType": "input",
      "region": "main",
      "nodeId": "1:235",
      "nodePath": "登录页/表单区/用户名输入框",
      "screenshots": [
        { "name": "highlight", "path": "elements/input-username.png" },
        { "name": "focus", "path": "elements/input-username-focus.png" },
        { "name": "error", "path": "elements/input-username-error.png" }
      ],
      "inputMeta": {
        "inputType": "text",
        "label": "用户名",
        "required": true,
        "fieldCategory": "username",
        "confidence": "inferred"
      },
      "changeType": "modified"
    }
  ]
}
```

### 增量更新机制

```
第 N 次运行：

1. 检测已有 manifest
   └── 存在 manifest.json？
       ├── 是 → 进入增量模式
       └── 否 → 全量生成（首次）

2. 增量模式流程：
   旧 manifest.json + 新 discovery.json（本次探测结果）
       ↓
   Diff 对比（按 nodeId/name 匹配）
       ↓
   标记 changeType：
     · added    → 新增的元素/模块
     · modified → 布局/属性/截图变化
     · unchanged → 无变化
     · removed  → 旧版有但新版没有
       ↓
   输出变更摘要，用户确认
       ↓
   只重新截图 added + modified
   unchanged 复用旧截图
       ↓
   生成新 manifest.json（version +1）
   旧版备份为 manifest.v{N-1}.json
```

### Diff 匹配规则

| 模式 | 匹配键 | 判断 modified 的依据 |
|------|--------|-------------------|
| Figma MCP | `nodeId` | 组件属性/位置/尺寸/文本变化 |
| 本地图片 | `name`（文件名） | 图片文件 hash 变化 |
| localhost | `selector` + `text` | DOM 属性变化 |

### 变更摘要示例

```markdown
## 📋 变更摘要（v1 → v2）

| 变更类型 | 数量 | 详情 |
|---------|------|------|
| ✅ 新增  | 2    | 忘记密码链接、验证码输入框 |
| ✏️ 修改  | 3    | 登录按钮（样式）、表单布局（间距）、页头（Logo） |
| ➖ 删除  | 1    | 第三方登录区域 |
| ⏸ 未变  | 8    | ... |

确认更新这些内容？[Y/n]
```

## 五、figma-capture 子 skill 规范

### skill.json

```json
{
  "name": "demo-doc-generator:figma-capture",
  "description": "从 Figma 设计稿或本地设计图获取页面结构和截图，输出 manifest.json"
}
```

### SKILL.md 核心流程

```
用户输入 → 判断输入类型
  ├── Figma URL → MCP 路径
  └── 本地文件夹 → 图片路径

MCP 路径：
  Step 1: get_metadata → 节点树概览
  Step 2: 用户选择要处理的 Frame（可能只需要其中几个页面）
  Step 3: get_design_context → 逐 Frame 提取组件详情
  Step 4: Claude 分析 → discovery.json
  Step 5: 检测已有 manifest → 增量 or 全量
  Step 6: Claude 生成 plan.json（截图计划）
  Step 7: get_screenshot → 按计划导出截图
  Step 8: 组装 manifest.json

图片路径：
  Step 1: Glob 扫描文件夹
  Step 2: 用户确认图片对应的页面名
  Step 3: Claude 视觉分析每张图 → discovery.json
  Step 4: 检测已有 manifest → 增量 or 全量
  Step 5: Claude 生成 plan.json
  Step 6: 复制图片到 screenshots/
  Step 7: 组装 manifest.json
```

### inputMeta 推断规则

Figma 设计稿没有 HTML 属性，需要从设计信息推断：

| 推断来源 | 可推断的 inputMeta 字段 |
|---------|----------------------|
| 组件名（如 `Input/Password`） | `inputType`, `fieldCategory` |
| 相邻文本节点（如 "手机号"） | `label`, `fieldCategory` |
| 星号标记（`*`）或文字"必填" | `required: true` |
| Placeholder 文本 | `label`（备选）, 格式提示 |
| 错误状态变体中的提示文字 | `title`（错误提示文案） |
| 组件属性/描述 | 自定义校验规则 |

所有推断字段统一标注 `confidence: "inferred"`。

### 截图策略

| 截图类型 | MCP 模式 | 图片模式 |
|---------|---------|---------|
| overview（全页） | `get_screenshot` 导出顶层 Frame | 直接使用用户提供的整页图 |
| elements（元素标注） | `get_screenshot` 导出单个组件节点 | Claude 标注区域坐标，裁剪原图 |
| 状态变体 | 导出 Variant 对应的 Frame | 用户需提供多状态设计图 |
| flows（流程） | 按 Frame 顺序排列 | 按文件名顺序排列 |

### 输出目录结构

```
demo-docs/
├── screenshots/
│   ├── overview/
│   │   ├── 首页-full.png
│   │   └── 登录页-full.png
│   ├── elements/
│   │   ├── btn-login.png
│   │   ├── input-username.png
│   │   └── input-username-error.png
│   ├── flows/
│   │   └── flow-login/
│   │       ├── step-01-输入账号.png
│   │       └── step-02-点击登录.png
│   ├── discovery.json
│   ├── plan.json
│   ├── manifest.json
│   └── manifest.v1.json
├── product-spec.md
└── user-guide.md
```

## 六、主入口改动

### 新增路由逻辑

```
用户调用 /demo-doc-generator
    ↓
判断输入源（或从用户消息自动判断）：

  1. 用户给了 figma.com URL
     → "检测到 Figma 设计稿，使用 Figma 模式"
     → 检查 MCP 连接状态
        ├── 已连接 → figma-capture（MCP 路径）
        └── 未连接 → 提示配置 MCP，或询问是否改用导出图片模式

  2. 用户给了本地文件夹路径
     → 扫描是否包含 PNG/JPG
        ├── 有图片 → figma-capture（图片路径）
        └── 无图片 → 提示"未找到设计图"

  3. 用户给了 localhost URL
     → capture（现有流程，不动）

  4. 用户未指定
     → 询问用户选择输入方式
```

### MCP 连接检查

```
检查 Figma MCP 是否可用：
  调用 get_metadata 测试
    ├── 成功 → 继续 MCP 流程
    └── 失败 → 提示：
        "Figma MCP 未连接，请先运行：
         claude mcp add --transport http figma https://mcp.figma.com/mcp --scope user
         然后在 /mcp 中完成认证。

         或者你可以从 Figma 导出 PNG 图片，使用本地图片模式。"
```

## 七、product-spec / user-guide 适配

### source 感知

读取 manifest 的 `source` 字段，调整措辞：

| 场景 | localhost 模式 | Figma 模式 |
|------|--------------|-----------|
| 文档标题前缀 | "XX系统 产品文档" | "XX系统 产品文档（基于设计稿）" |
| inputMeta confidence=inferred | 不会出现 | 校验规则标注"⚠️ 基于设计稿推断，请以开发实现为准" |
| 截图标注 | "当前页面截图" | "设计稿截图" |
| 交互描述 | 基于真实 DOM 行为 | 基于设计意图描述 |

### changeType 感知（增量更新）

当 manifest 中存在 `changeType` 字段时，文档进入增量模式：

```
读取已有文档（product-spec.md / user-guide.md）
    ↓
按 manifest entries 的 changeType 处理：

  "unchanged" → 保留原文档中对应章节，不动
  "modified"  → 重新生成该章节，替换原文
  "added"     → 在合适位置插入新章节
  "removed"   → 删除对应章节
    ↓
在文档末尾追加变更记录：

## 变更记录

| 日期 | 版本 | 变更内容 |
|------|------|---------|
| 2026-03-02 | v2 | 修改：登录按钮样式；新增：验证码输入框；删除：第三方登录 |
| 2026-03-01 | v1 | 初始版本 |
```

### 章节定位策略

```
匹配规则：
  manifest entry.name → 文档中的 ### 三级标题

  例：entry.name = "登录按钮"
  → 在文档中查找 ### 登录按钮 或包含"登录按钮"的三级标题
  → 替换该标题到下一个同级标题之间的内容
```

## 八、改动范围汇总

| 文件 | 改动类型 | 改动量 |
|------|---------|-------|
| `demo-doc-generator/SKILL.md` | 修改 | 增加路由逻辑 + MCP 检查（约 40 行） |
| `demo-doc-generator/figma-capture/skill.json` | **新增** | 配置文件 |
| `demo-doc-generator/figma-capture/SKILL.md` | **新增** | 完整工作流（约 300 行） |
| `demo-doc-generator/product-spec/SKILL.md` | 修改 | source 感知 + changeType 处理（约 20 行） |
| `demo-doc-generator/user-guide/SKILL.md` | 修改 | source 感知 + changeType 处理（约 20 行） |
| `demo-doc-generator/capture/` | **不动** | 零改动 |

## 九、Figma MCP 前置条件

使用 MCP 模式前需要一次性配置：

```bash
# 添加 Figma MCP Server
claude mcp add --transport http figma https://mcp.figma.com/mcp --scope user

# 在 Claude Code 中认证
# /mcp → 选 figma → Authenticate → Allow Access
```

## 十、参考资料

- [Figma MCP Server 官方指南](https://help.figma.com/hc/en-us/articles/32132100833559-Guide-to-the-Figma-MCP-server)
- [Figma MCP Tools 文档](https://developers.figma.com/docs/figma-mcp-server/tools-and-prompts/)
- [Claude Code + Figma MCP 集成](https://www.builder.io/blog/claude-code-figma-mcp-server)
- [Figma MCP Remote Server 安装](https://developers.figma.com/docs/figma-mcp-server/remote-server-installation/)
