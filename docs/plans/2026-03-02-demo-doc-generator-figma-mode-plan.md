# Demo-Doc-Generator Figma 模式实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为 demo-doc-generator 新增 Figma 设计稿输入模式，支持 Figma MCP Server 和本地设计图两种路径，并支持增量更新。

**Architecture:** 新增 `figma-capture` 子 skill 与现有 `capture` 平级，共享同一 manifest.json 格式。主入口增加路由逻辑，product-spec/user-guide 增加 source 感知和 changeType 增量更新处理。

**Tech Stack:** Claude Code Skills (SKILL.md)、Figma MCP Server (get_metadata/get_design_context/get_screenshot)

**设计文档:** `docs/plans/2026-03-02-demo-doc-generator-figma-mode-design.md`

---

### Task 1: 创建 figma-capture 子 skill 配置

**Files:**
- Create: `skills/demo-doc-generator/figma-capture/skill.json`

**Step 1: 创建目录和配置文件**

```bash
mkdir -p skills/demo-doc-generator/figma-capture
```

**Step 2: 写入 skill.json**

```json
{
  "name": "demo-doc-generator:figma-capture",
  "description": "从 Figma 设计稿或本地设计图获取页面结构和截图，输出 manifest.json"
}
```

**Step 3: 提交**

```bash
git add skills/demo-doc-generator/figma-capture/skill.json
git commit -m "feat: add figma-capture sub-skill config"
```

---

### Task 2: 编写 figma-capture SKILL.md — MCP 路径

**Files:**
- Create: `skills/demo-doc-generator/figma-capture/SKILL.md`

这是最大的 Task，需要编写完整的 SKILL.md。分为 MCP 路径和图片路径两部分，本 Task 先写 MCP 路径。

**Step 1: 创建 SKILL.md 骨架 + MCP 路径**

写入以下完整内容：

````markdown
---
name: demo-doc-generator:figma-capture
description: 从 Figma 设计稿或本地设计图获取页面结构和截图，输出 manifest.json
---

# Figma 设计稿截图与结构提取

## 职责

从 Figma 设计稿或本地设计图中提取页面结构、组件信息和截图，输出与 capture 子 skill 兼容的 manifest.json，供 product-spec 和 user-guide 子 skill 消费。

## 输入模式判断

根据用户输入自动判断路径：

| 输入 | 判断规则 | 执行路径 |
|------|---------|---------|
| 含 `figma.com` 的 URL | URL 匹配 | MCP 路径 |
| 本地文件夹路径 | 文件夹含 PNG/JPG 文件 | 图片路径 |

## 路径 1: Figma MCP 模式

### 前置检查

尝试调用 Figma MCP 的 `get_metadata` 工具测试连接：

- **成功** → 继续 MCP 流程
- **失败** → 向用户展示配置指引：

```
Figma MCP 未连接。请先执行以下配置：

1. 运行命令：
   claude mcp add --transport http figma https://mcp.figma.com/mcp --scope user

2. 重启 Claude Code，执行 /mcp → 选择 figma → Authenticate → Allow Access

配置完成后重新调用本 skill。

或者，你也可以从 Figma 导出设计图为 PNG，使用本地图片模式。
```

若用户选择切换到图片模式 → 跳转路径 2。

### Phase A: 结构探测

**A1: 获取文件概览**

从用户提供的 Figma URL 中提取 file key（URL 格式：`https://www.figma.com/design/{fileKey}/...`）。

调用 `get_metadata`，获取文件节点树概览：
- 页面列表（Page）
- 每个页面下的顶层 Frame 列表
- 节点 ID 和名称

**A2: 用户选择 Frame**

用 `AskUserQuestion` 展示发现的 Frame 列表，让用户多选要处理的 Frame：

```
发现以下设计页面/Frame，请选择要处理的：
□ 首页（Frame: 1:23）— 包含 12 个子节点
□ 登录页（Frame: 1:45）— 包含 8 个子节点
□ 个人设置（Frame: 1:67）— 包含 15 个子节点
□ 数据看板（Frame: 1:89）— 包含 20 个子节点
```

**A3: 获取详细结构**

对用户选中的每个 Frame，调用 `get_design_context`，获取：
- 组件类型（Button/Input/Select/Nav/Card/...）
- Auto Layout 约束（布局方向、间距、对齐）
- 文本内容（所有文本节点）
- Design Token（颜色、字体、圆角）
- Variant 信息（状态变体：default/hover/disabled/error/...）

### Phase B: 智能分析

基于 `get_design_context` 返回的结构化数据，Claude 执行以下分析：

**B1: 模块发现**

按 Frame 层级推断页面分区：
- 顶部区域（含 Logo/导航）→ `header`
- 侧边栏（含菜单列表）→ `nav`
- 主内容区 → `main`
- 侧边信息栏 → `aside`
- 底部区域 → `footer`

依据：Frame 名称、位置（y 坐标排序）、Auto Layout 方向。

**B2: 元素分组与分类**

按组件类型对元素分类：

| 组件类型 | interactionType | 判断依据 |
|---------|----------------|---------|
| Button / 含 "按钮" 的组件 | `click` | 组件名含 Button/Btn/按钮 |
| Input / TextField / TextArea | `input` | 组件名含 Input/Field/输入 |
| Select / Dropdown / Picker | `select` | 组件名含 Select/Dropdown/选择 |
| Toggle / Switch | `toggle` | 组件名含 Toggle/Switch/开关 |
| Link / 含跳转的元素 | `navigate` | 组件名含 Link/链接 或有 prototype 连接 |
| Tab / Accordion / Collapse | `expand` | 组件名含 Tab/Accordion/折叠 |
| 其他可交互组件 | `click` | 有 Variant 变体或 prototype 交互 |

**B3: inputMeta 推断**

对识别为 `input` 类型的组件，从设计信息推断 inputMeta：

| 推断来源 | 推断字段 | 推断规则 |
|---------|---------|---------|
| 组件名（如 `Input/Password`） | `inputType`, `fieldCategory` | Password→password, Email→email, Phone→phone... |
| 相邻/内嵌的文本节点 | `label` | 找最近的文本节点作为标签名 |
| 星号 `*` 文本或红色标记 | `required: true` | 检测 `*` 或 "必填" 文字 |
| Placeholder 样式文本（灰色/浅色） | `label`（备选） | 作为 label 的备选来源 |
| 错误状态 Variant 中的文本 | `title` | 提取错误提示文案 |
| 组件名中的数字限制（如 `Input/6digit`） | `maxlength` | 提取数字作为长度限制 |

所有推断字段标注 `"confidence": "inferred"`。

**fieldCategory 推断规则（按优先级）：**

| fieldCategory | 推断依据 |
|---|---|
| `password` | 组件名含 Password/密码，或 label 含 "密码" |
| `email` | 组件名含 Email/邮箱，或 label 含 "邮箱/email" |
| `phone` | 组件名含 Phone/Tel/手机，或 label 含 "手机/电话/号码" |
| `username` | label 含 "用户名/账号/Account" |
| `name` | label 含 "姓名/昵称/Name"（排除 username） |
| `code` | label 含 "验证码/code/captcha" |
| `url` | label 含 "网址/链接/URL" |
| `id_number` | label 含 "身份证/ID" |
| `address` | label 含 "地址/Address" |
| `date` | 组件名含 DatePicker/日期 |
| `number` | 组件名含 Number/数量 |
| `generic` | 以上均不匹配 |

**B4: 业务流程推断**

从 Frame 的命名和排列顺序推断业务流程：
- Frame 名含 "Step"/"步骤" 编号 → 多步骤流程
- 多个相关 Frame（如 "登录-默认"、"登录-填写中"、"登录-成功"）→ 状态流转
- 原型连接（如有）→ 页面间跳转流程

**B5: 输出 discovery.json**

将分析结果输出为 `discovery.json`：

```json
{
  "source": "figma",
  "figmaFileKey": "{从 URL 提取}",
  "figmaFileName": "{从 get_metadata 获取}",
  "title": "{figmaFileName}",
  "url": "{用户提供的 Figma URL}",
  "viewport": "{顶层 Frame 的尺寸，如 1440x900}",
  "pages": [
    {
      "pageId": "{Figma Page 节点 ID}",
      "pageName": "{Page 名称}",
      "frames": ["{Frame 节点 ID}", "..."]
    }
  ],
  "elements": [
    {
      "name": "{组件名称或文案}",
      "text": "{按钮/链接的文案，输入框为空}",
      "interactionType": "{click|input|navigate|toggle|select|expand}",
      "region": "{header|nav|main|aside|footer}",
      "nodeId": "{Figma 节点 ID}",
      "nodePath": "{页面/Frame/组件 层级路径}",
      "componentName": "{Figma 组件名，如 Button/Primary}",
      "variants": {
        "state": ["default", "hover", "disabled"],
        "size": ["medium"]
      },
      "selector": null,
      "tag": null,
      "inputMeta": null
    }
  ],
  "stats": {
    "totalElements": 0,
    "byRegion": {},
    "byInteractionType": {},
    "byFieldCategory": {}
  }
}
```

表单元素的 `inputMeta` 字段格式：

```json
{
  "inputType": "{text|password|email|tel|number|url|date}",
  "name": null,
  "autocomplete": null,
  "label": "{从设计稿推断的标签}",
  "required": true,
  "maxlength": null,
  "minlength": null,
  "pattern": null,
  "min": null,
  "max": null,
  "step": null,
  "title": "{错误提示文案，从错误状态 Variant 提取}",
  "inputMode": null,
  "fieldCategory": "{推断的字段类型}",
  "confidence": "inferred"
}
```

### Phase C: 增量检测

检查是否存在已有的 `manifest.json`：

**无已有 manifest（首次生成）：**
- 跳过增量检测，直接进入 Phase D

**有已有 manifest（增量更新）：**

1. 读取旧 manifest.json
2. 对比旧 manifest entries 和新 discovery.json elements：
   - 匹配键：`nodeId`（MCP 模式）或 `name`（图片模式）
   - 判断 modified：组件属性/文本/位置变化
3. 为每个 entry 标记 `changeType`：
   - `added` — 新 discovery 有，旧 manifest 无
   - `modified` — 两边都有，但属性/文本有变化
   - `unchanged` — 两边都有，且无变化
   - `removed` — 旧 manifest 有，新 discovery 无
4. 展示变更摘要：

```markdown
## 变更摘要（v{N-1} → v{N}）

| 变更类型 | 数量 | 详情 |
|---------|------|------|
| ✅ 新增  | {n}  | {元素名列表} |
| ✏️ 修改  | {n}  | {元素名列表} |
| ➖ 删除  | {n}  | {元素名列表} |
| ⏸ 未变  | {n}  | ... |

确认更新这些内容？
```

5. 用 `AskUserQuestion` 让用户确认
6. 备份旧 manifest 为 `manifest.v{N-1}.json`

### Phase D: 截图计划与执行

**D1: 生成截图计划 plan.json**

基于 discovery.json 和 changeType（如有），生成截图计划：

```json
{
  "overview": [
    {
      "name": "{Frame 名称}",
      "nodeId": "{Frame 节点 ID}",
      "description": "页面全局截图",
      "changeType": null
    }
  ],
  "elements": [
    {
      "name": "{元素名}",
      "nodeId": "{节点 ID}",
      "nodePath": "{层级路径}",
      "interactionType": "{类型}",
      "region": "{区域}",
      "inputMeta": {},
      "variants": ["default", "hover", "error"],
      "changeType": "modified"
    }
  ],
  "flows": [
    {
      "name": "{流程名}",
      "description": "{流程描述}",
      "steps": [
        {
          "name": "{步骤名}",
          "nodeId": "{对应 Frame/Variant 节点 ID}",
          "description": "{步骤描述}"
        }
      ]
    }
  ]
}
```

**增量模式下：** `changeType` 为 `unchanged` 的条目不重新截图，复用旧截图路径。

**D2: 展示截图计划**

```
截图计划：
· 全局截图: {N} 张（{M} 个 Frame）
· 元素截图: {N} 张（{M} 个组件，含变体状态）
· 流程截图: {N} 张（{M} 个流程）
· 预计截图总数: {N} 张
{增量模式下追加：}
· 复用旧截图: {N} 张（未变化的元素）
```

用 `AskUserQuestion` 让用户确认后执行。

**D3: 执行截图**

对 plan.json 中的每个条目（排除 `changeType: "unchanged"`）：

1. **overview 截图：** 调用 `get_screenshot`，传入顶层 Frame 的 nodeId
   - 保存到 `screenshots/overview/{frame-name}-full.png`

2. **elements 截图：** 调用 `get_screenshot`，传入组件的 nodeId
   - 默认状态：保存到 `screenshots/elements/{element-name}.png`
   - 如有 Variant 变体：逐个切换变体状态，分别截图
     - 保存到 `screenshots/elements/{element-name}-{state}.png`

3. **flows 截图：** 调用 `get_screenshot`，传入每个步骤对应的 Frame/Variant nodeId
   - 保存到 `screenshots/flows/{flow-name}/step-{NN}-{step-name}.png`

### Phase E: 输出 manifest.json

组装最终的 manifest.json：

```json
{
  "source": "figma",
  "url": "{Figma URL}",
  "figmaFileKey": "{file key}",
  "figmaVersion": "{文件最后修改时间}",
  "pageName": "{处理的页面名，多页面用逗号分隔}",
  "viewport": "{Frame 尺寸}",
  "capturedAt": "{当前时间}",
  "version": 1,
  "previousManifest": null,
  "entries": [
    {
      "category": "overview|elements|flows",
      "name": "{名称}",
      "interactionType": "{类型}",
      "region": "{区域}",
      "nodeId": "{Figma 节点 ID}",
      "nodePath": "{层级路径}",
      "screenshots": [
        { "name": "full|highlight|hover|error|step-01", "path": "{相对路径}" }
      ],
      "inputMeta": {},
      "changeType": null
    }
  ]
}
```

**增量模式下：**
- `version` 递增
- `previousManifest` 指向备份文件路径
- 每个 entry 带 `changeType` 标记
- `removed` 的元素仍保留在 entries 中（标记为 removed），供文档生成时删除对应章节

### Phase F: 结果确认

展示截图结果摘要：

```
截图完成：
· 实际截图: {N} 张
· 输出目录: demo-docs/screenshots/
· manifest.json 已生成（版本 v{N}）
{增量模式下追加：}
· 新增: {n} 张 | 更新: {n} 张 | 复用: {n} 张
· 已备份旧版本: manifest.v{N-1}.json
```

---

## 路径 2: 本地图片模式

### Phase A: 图片扫描

**A1: 扫描文件夹**

对用户提供的文件夹路径，使用 Glob 扫描：
- 匹配 `*.png`, `*.jpg`, `*.jpeg` 文件
- 按文件名自然排序

**A2: 用户确认页面映射**

展示发现的图片，让用户确认/修改页面名映射：

```
发现以下设计图：
1. 01-首页.png → 页面名：首页
2. 02-登录.png → 页面名：登录
3. 03-注册.png → 页面名：注册
4. 04-个人设置.png → 页面名：个人设置

文件名将用作页面名。如需修改，请指出。
```

用 `AskUserQuestion` 确认。

### Phase B: 视觉分析

对每张设计图，使用 Read 工具读取图片，Claude 进行视觉分析：

**B1: 页面结构识别**

- 识别页面分区（header/nav/main/aside/footer）
- 识别布局方式（单栏/双栏/三栏）
- 确定页面尺寸（viewport）

**B2: UI 元素识别**

从图中识别所有可交互元素：
- 按钮（矩形+文字，有背景色或边框）
- 输入框（矩形+placeholder 文字，通常灰色边框）
- 下拉选择（带箭头的输入框）
- 开关/Toggle
- 链接（带下划线或蓝色文字）
- 标签页/Tab

**B3: inputMeta 推断**

与 MCP 模式的 B3 规则相同，但数据来源不同：
- 从图中 OCR 识别标签文字 → `label`
- 从星号 `*` 视觉标记 → `required`
- 从输入框旁的提示文字 → 推断 `fieldCategory`

精度低于 MCP 模式，所有字段标注 `"confidence": "inferred"`。

**B4: 业务流程推断**

从图片的文件名顺序和页面内容推断流程关系。

**B5: 输出 discovery.json**

格式与 MCP 模式相同，但 `source` 为 `"local-images"`，`nodeId` 使用 `"img-{序号}"` 格式。

### Phase C-F: 与 MCP 模式相同

- **Phase C: 增量检测** — 相同流程，匹配键改为 `name`（基于文件名）
- **Phase D: 截图计划与执行** — 直接复制/裁剪用户提供的图片到 screenshots/ 目录
  - overview：直接复制整张图
  - elements：如能精确定位元素区域则裁剪，否则使用整张图并在描述中标注位置
- **Phase E: 输出 manifest.json** — 格式相同
- **Phase F: 结果确认** — 格式相同

---

## 输出目录结构

```
demo-docs/
├── screenshots/
│   ├── overview/
│   │   ├── {页面名}-full.png
│   │   └── ...
│   ├── elements/
│   │   ├── {元素名}.png
│   │   ├── {元素名}-{状态}.png
│   │   └── ...
│   ├── flows/
│   │   └── {流程名}/
│   │       ├── step-01-{步骤名}.png
│   │       └── ...
│   ├── discovery.json
│   ├── plan.json
│   ├── manifest.json
│   └── manifest.v{N}.json        # 历史版本备份
├── product-spec.md
└── user-guide.md
```

## 注意事项

- MCP 模式需要预先配置 Figma MCP Server（远程或桌面版）
- 本地图片模式建议用户按 `{序号}-{页面名}.png` 格式命名设计图
- 所有从设计稿推断的 inputMeta 字段标注 `confidence: "inferred"`
- 增量更新时旧版 manifest 自动备份，支持回溯
- `removed` 的 entry 保留在 manifest 中供文档删除对应章节，不删除旧截图文件
````

**Step 2: 通读检查 SKILL.md 完整性**

确认包含：
- ✅ 两条路径（MCP + 图片）
- ✅ 6 个 Phase（A-F）
- ✅ discovery.json 完整 schema
- ✅ manifest.json 完整 schema
- ✅ inputMeta 推断规则表
- ✅ 增量检测机制
- ✅ 变更摘要模板
- ✅ 输出目录结构

**Step 3: 提交**

```bash
git add skills/demo-doc-generator/figma-capture/SKILL.md
git commit -m "feat: add figma-capture SKILL.md with MCP and local image paths"
```

---

### Task 3: 修改主入口 SKILL.md — 增加路由逻辑

**Files:**
- Modify: `skills/demo-doc-generator/SKILL.md`

**Step 1: 更新 frontmatter 描述**

将第 3 行：
```
description: 前端Demo文档生成器（主入口），页面探测 → 分层截图 → 产品文档 + 用户操作说明，可对任何 localhost 前端页面使用
```
改为：
```
description: 前端Demo文档生成器（主入口），支持 localhost 页面 / Figma 设计稿 / 本地设计图三种输入，生成产品文档 + 用户操作说明
```

**Step 2: 更新概述段落**

将第 8-14 行的概述替换为：

```markdown
## 概述

通用型工具：支持三种输入源，自动探测页面/设计稿结构，生成两类文档：
- **产品文档**（product-spec.md）：面向产品/开发/设计/测试团队
- **用户操作说明**（user-guide.md）：面向终端用户

支持的输入源：
| 输入源 | 说明 | 使用场景 |
|--------|------|---------|
| localhost URL | 对运行中的前端页面自动截图 | Demo 已部署，功能可交互 |
| Figma 设计稿 | 通过 MCP Server 读取结构化设计数据 | 设计稿已完成，开发未开始或样式有变更 |
| 本地设计图 | 从 PNG/JPG 图片进行 AI 视觉分析 | 无 MCP 或需要快速处理导出图 |

核心原则：**截图只做一次，文档各取所需**。
```

**Step 3: 更新子 Skill 团队表格**

将第 16-24 行的子 Skill 团队表替换为：

```markdown
## 子 Skill 团队

| 子 Skill | 职责 | 适用输入源 | SKILL.md 位置 |
|----------|------|-----------|---------------|
| capture | 页面探测 + 分层截图 | localhost URL | `capture/SKILL.md` |
| figma-capture | 设计稿结构提取 + 截图 | Figma URL / 本地设计图 | `figma-capture/SKILL.md` |
| product-spec | 产品文档生成 | 所有（消费 manifest.json） | `product-spec/SKILL.md` |
| user-guide | 用户操作说明生成 | 所有（消费 manifest.json） | `user-guide/SKILL.md` |

**重要:** 子 skill 不通过 Skill tool 嵌套调用，而是直接读取对应 `子skill/SKILL.md` 文件并在当前上下文中就地执行。
```

**Step 4: 替换 Step 1（确定输入源）**

将第 28-52 行的 "### Step 1: 确定 URL" 替换为：

```markdown
### Step 1: 确定输入源

支持三种输入模式，根据用户输入自动判断或询问。

**自动判断规则：**
- 用户输入含 `figma.com` → Figma 模式
- 用户输入含 `localhost` 或 `127.0.0.1` → localhost 模式
- 用户输入为本地文件夹路径 → 本地图片模式

**无法自动判断时，** 用 `AskUserQuestion` 询问：

- localhost URL — 对运行中的前端页面截图
- Figma 设计稿 — 通过 Figma URL 读取设计数据（需配置 MCP）
- 本地设计图 — 从导出的 PNG/JPG 图片分析

#### localhost 模式

支持单页面和多页面两种模式。

如果用户在调用时传入了 URL（如 `/demo-doc-generator http://localhost:3000`），直接使用。

否则，用 `AskUserQuestion` 询问：

- 单页面模式 — 只截一个页面
- 多页面模式 — 截多个页面/路由（适合 SPA 应用）

**单页面模式：** 用户提供一个 URL。

**多页面模式：** 用户提供多个 URL（逐行输入），例如：
```
http://localhost:3000/
http://localhost:3000/dashboard
http://localhost:3000/settings
```

多页面模式下的执行策略：
- 每个 URL 独立执行阶段 0（探测）和阶段 1（截图）
- 截图输出到各自的子目录：`demo-docs/screenshots/{page-name}/`（page-name 取 URL path，`/` 对应 `index`）
- manifest.json 合并所有页面的 entries，每个 entry 额外增加 `"page"` 字段标注来源页面
- 文档生成阶段（阶段 2、3）读取合并后的 manifest，按页面分节组织内容

#### Figma 模式

用户提供 Figma 文件 URL（如 `https://www.figma.com/design/abc123/MyDesign`）。

**MCP 连接检查：** 尝试调用 `get_metadata` 测试连接。若失败，向用户展示 MCP 配置指引（详见 `figma-capture/SKILL.md`），或询问是否改用本地图片模式。

#### 本地图片模式

用户提供本地文件夹路径，文件夹内应包含 PNG/JPG 格式的设计图。

建议命名格式：`{序号}-{页面名}.png`（如 `01-首页.png`）。
```

**Step 5: 更新 Step 2（登录检查）**

在 Step 2 的开头增加模式判断：

将第 54 行 `### Step 2: 检查是否需要登录` 替换为：

```markdown
### Step 2: 检查是否需要登录（仅 localhost 模式）

> 此步骤仅在 localhost 模式下执行。Figma 模式和本地图片模式跳过此步骤。
```

**Step 6: 更新 Step 3（已有截图检查）— 增加增量更新说明**

将第 76-81 行替换为：

```markdown
### Step 3: 检查已有截图

检查当前项目目录下是否已有 `demo-docs/screenshots/manifest.json`：

- **有 manifest.json** → 用 `AskUserQuestion` 询问：
  - 增量更新 — 仅更新变化部分（对比新旧设计，只重新截图和更新变化的模块）
  - 基于已有截图生成文档（跳过截图阶段）
  - 重新截图并生成文档（覆盖已有截图）

- **无 manifest.json** → 直接进入截图阶段
```

**Step 7: 更新执行流程图**

将第 92-101 行的执行流程替换为：

```markdown
## 执行流程

### localhost 模式

```
阶段 0        阶段 1         阶段 2          阶段 3
页面探测  →   截图执行  →    产品文档  →     用户指南

· 加载页面     · 生成截图计划   · 读取 manifest  · 读取 manifest
· 提取 DOM     · ⏸ 用户确认    · 阅读截图       · 阅读截图
· 发现模块     · 执行截图      · 生成文档       · 生成文档
· ⏸ 用户选模块  · 输出 manifest · 输出 md        · 输出 md
```

### Figma / 本地图片模式

```
阶段 0         阶段 1          阶段 2          阶段 3
结构探测  →    截图获取  →     产品文档  →     用户指南

· MCP/视觉分析  · 增量检测       · 读取 manifest  · 读取 manifest
· 组件识别      · 生成截图计划    · 阅读截图       · 阅读截图
· inputMeta推断 · ⏸ 用户确认     · 生成文档       · 生成文档
· ⏸ 用户选Frame · 导出/复制截图   · 输出 md        · 输出 md
                · 输出 manifest
```
```

**Step 8: 更新阶段 0 和阶段 1，增加 Figma 分支**

在阶段 0（第 103-116 行）后面追加 Figma 分支说明：

将第 103 行的 `### 阶段 0: 页面探测与模块发现` 替换为：

```markdown
### 阶段 0: 页面探测与模块发现

#### localhost 模式

读取 `capture/SKILL.md`，执行**阶段 A**（页面探测）。

探测完成后，从 `discovery.json` 中提取模块列表，用 `AskUserQuestion` 展示卡片让用户选择要处理的模块（支持多选）。

卡片格式示例：
```
发现以下模块，请选择要处理的模块：
□ 导航栏 — 3 个按钮
□ 用户管理 — 8 个输入项 + 2 个按钮
□ 数据看板 — 5 个图表区域
□ 系统设置 — 4 个开关 + 1 个表单
```

#### Figma / 本地图片模式

读取 `figma-capture/SKILL.md`，执行 **Phase A**（结构探测）和 **Phase B**（智能分析）。

- Figma MCP 模式：调用 get_metadata 获取节点树，用户选择要处理的 Frame
- 本地图片模式：扫描文件夹，用户确认页面映射
```

将第 122 行的 `### 阶段 1: 智能分析与截图` 替换为：

```markdown
### ⏸ 确认节点 1: 模块/Frame 选择

用户选择后继续。

### 阶段 1: 智能分析与截图

#### localhost 模式

继续执行 `capture/SKILL.md` 的**阶段 B**（智能分析）和**阶段 C**（执行截图）。

- Claude 对选中模块的元素进行分组、优先级判定、流程识别
- 生成截图计划 JSON

#### Figma / 本地图片模式

继续执行 `figma-capture/SKILL.md` 的 **Phase C**（增量检测）、**Phase D**（截图计划与执行）、**Phase E**（输出 manifest）。

- 增量模式下展示变更摘要供用户确认
- 截图通过 MCP get_screenshot 导出或直接复制本地图片
```

**Step 9: 更新"重新截图"章节**

将第 185-187 行替换为：

```markdown
## 重新截图

当检测到已有 `manifest.json` 且用户选择重新截图时，会**完整重新执行**截图流程（覆盖已有截图和 manifest），然后重新生成文档。

## 增量更新

当检测到已有 `manifest.json` 且用户选择增量更新时：

1. 重新执行探测阶段，获取最新的 discovery.json
2. 与旧 manifest 做 Diff 对比，标记 changeType（added/modified/unchanged/removed）
3. 展示变更摘要供用户确认
4. 仅对 added 和 modified 的元素重新截图，unchanged 复用旧截图
5. 生成新版 manifest（version +1），备份旧版
6. 文档生成时根据 changeType 增量更新对应章节
```

**Step 10: 更新注意事项**

将第 189-195 行替换为：

```markdown
## 注意事项

- **localhost 模式：** 首次使用前需运行 `setup.sh` 安装 Playwright 和 Chromium，确保目标页面的本地开发服务已启动
- **Figma 模式：** 需预先配置 Figma MCP Server（`claude mcp add --transport http figma https://mcp.figma.com/mcp --scope user`）
- **本地图片模式：** 建议按 `{序号}-{页面名}.png` 格式命名设计图
- 截图和文档统一输出到当前项目的 `demo-docs/` 目录
- 增量更新时旧版 manifest 自动备份，支持回溯
- 从设计稿推断的表单校验规则会标注"推测"，区别于 localhost 模式的精确提取
```

**Step 11: 提交**

```bash
git add skills/demo-doc-generator/SKILL.md
git commit -m "feat: add Figma/local-image routing to demo-doc-generator main entry"
```

---

### Task 4: 修改 product-spec SKILL.md — source 感知 + changeType 处理

**Files:**
- Modify: `skills/demo-doc-generator/product-spec/SKILL.md`

**Step 1: 在硬性规则后新增 source 感知规则**

在第 28 行 `</HARD-RULES>` 后追加：

```markdown

## Source 感知规则

读取 manifest.json 的 `source` 字段，根据数据来源调整文档生成：

| 规则 | `source: "localhost"` | `source: "figma"` 或 `"local-images"` |
|------|----------------------|--------------------------------------|
| 文档标题 | "{模块名} 产品文档" | "{模块名} 产品文档（基于设计稿）" |
| 截图标注 | "当前页面截图" | "设计稿截图" |
| 交互描述 | 基于真实 DOM 行为描述 | 基于设计意图描述 |
| inputMeta confidence=inferred | 不会出现 | 校验规则旁标注"⚠️ 基于设计稿推断，请以开发实现为准" |

当 `source` 为 `"figma"` 或 `"local-images"` 时，在文档开头添加提示：

> 📋 本文档基于设计稿生成。标注 ⚠️ 的内容为推测，具体实现以开发为准。
```

**Step 2: 在文档结构前新增增量更新规则**

在第 39 行 `## 文档结构` 前追加：

```markdown
## 增量更新规则

当 manifest.json 中的 entries 包含 `changeType` 字段时，进入增量更新模式：

**前提：** 已存在 `{project_dir}/demo-docs/product-spec.md`（上一版文档）。

**处理策略：**

| changeType | 处理方式 |
|-----------|---------|
| `unchanged` | 保留原文档中对应章节内容，不重新生成 |
| `modified` | 定位原文档中对应的三级标题 `###`，重新生成该章节内容并替换 |
| `added` | 在对应区域（region）的末尾插入新章节 |
| `removed` | 删除原文档中对应的三级标题及其内容 |

**章节定位规则：**
- manifest entry 的 `name` 字段 → 匹配文档中的 `####` 四级标题（功能说明卡片标题）
- 从匹配标题开始，到下一个同级标题之间的所有内容为该章节范围

**变更记录：**

在文档末尾追加变更记录章节：

```markdown
## 变更记录

| 日期 | 版本 | 变更内容 |
|------|------|---------|
| {当前日期} | v{version} | {变更摘要：新增/修改/删除了哪些内容} |
```

**全量模式（无 changeType 或首次生成）：** 按以下文档结构正常生成，不追加变更记录。

```

**Step 3: 更新表单校验规则章节的来源标注**

在第 126 行 `#### 通用校验（适用于所有输入框）` 后的第 128 行追加一行：

在 `以下规则从 HTML 属性中直接提取，标注 ✅ 为确定规则：` 后追加：

```markdown

> 当 `source` 为 `"figma"` 或 `"local-images"` 时，将此行改为："以下规则从设计稿推断，标注 ✅ 为设计稿中明确标注的规则，⚠️ 为推测规则。"
> 当 inputMeta 的 `confidence` 为 `"inferred"` 时，原本标注 ✅ 的规则改标为 ⚠️。
```

**Step 4: 提交**

```bash
git add skills/demo-doc-generator/product-spec/SKILL.md
git commit -m "feat: add source awareness and incremental update to product-spec"
```

---

### Task 5: 修改 user-guide SKILL.md — source 感知 + changeType 处理

**Files:**
- Modify: `skills/demo-doc-generator/user-guide/SKILL.md`

**Step 1: 在硬性规则后新增 source 感知规则**

在第 28 行 `</HARD-RULES>` 后追加：

```markdown

## Source 感知规则

读取 manifest.json 的 `source` 字段，根据数据来源调整文档生成：

| 规则 | `source: "localhost"` | `source: "figma"` 或 `"local-images"` |
|------|----------------------|--------------------------------------|
| 截图标注 | "当前页面截图" | "设计稿截图" |
| 填写提示来源 | 精确（来自 HTML 属性） | 推断（来自设计稿） |
| 操作描述 | "点击这里" 等具体操作 | "在这里你可以..." 等意图描述 |

当 `source` 为 `"figma"` 或 `"local-images"` 时，在文档开头添加提示：

> 📋 本指南基于设计稿生成，实际页面操作可能略有差异。
```

**Step 2: 在文档结构前新增增量更新规则**

在第 39 行 `## 文档结构` 前追加：

```markdown
## 增量更新规则

当 manifest.json 中的 entries 包含 `changeType` 字段时，进入增量更新模式：

**前提：** 已存在 `{project_dir}/demo-docs/user-guide.md`（上一版文档）。

**处理策略：**

| changeType | 处理方式 |
|-----------|---------|
| `unchanged` | 保留原文档中对应章节内容，不重新生成 |
| `modified` | 定位原文档中对应的标题，重新生成该部分内容并替换 |
| `added` | 在操作指南章节末尾追加新任务 |
| `removed` | 删除原文档中对应的任务章节 |

**章节定位规则：**
- flows 类 entry → 匹配 `#### 如何{任务描述}` 四级标题
- 其他 entry → 匹配功能导航中对应区域的描述段落

**变更记录：**

在文档末尾追加变更记录章节：

```markdown
## 变更记录

| 日期 | 版本 | 变更内容 |
|------|------|---------|
| {当前日期} | v{version} | {变更摘要} |
```

**全量模式（无 changeType 或首次生成）：** 按以下文档结构正常生成，不追加变更记录。

```

**Step 3: 提交**

```bash
git add skills/demo-doc-generator/user-guide/SKILL.md
git commit -m "feat: add source awareness and incremental update to user-guide"
```

---

### Task 6: 更新项目 CLAUDE.md — 反映新子 skill

**Files:**
- Modify: `CLAUDE.md`

**Step 1: 在 demo-doc-generator 描述中新增 figma-capture 子 skill**

在 CLAUDE.md 中 demo-doc-generator 的描述部分，将子 skill 列表从 3 个更新为 4 个：

在现有的：
```markdown
- 包含 3 个子 skill：
  - `demo-doc-generator:capture` - 页面探测 + 分层截图
  - `demo-doc-generator:product-spec` - 产品文档生成（业务流程图 + 数据流转图）
  - `demo-doc-generator:user-guide` - 用户操作说明生成（Step by Step）
```

改为：
```markdown
- 支持三种输入源：localhost URL / Figma 设计稿 / 本地设计图
- 支持增量更新：设计稿变更后只更新变化部分
- 包含 4 个子 skill：
  - `demo-doc-generator:capture` - 页面探测 + 分层截图（localhost 模式）
  - `demo-doc-generator:figma-capture` - 设计稿结构提取 + 截图（Figma / 本地图片模式）
  - `demo-doc-generator:product-spec` - 产品文档生成（业务流程图 + 数据流转图）
  - `demo-doc-generator:user-guide` - 用户操作说明生成（Step by Step）
```

**Step 2: 更新目录结构中的 demo-doc-generator 部分**

在目录结构的 demo-doc-generator 部分追加 figma-capture：

```
├── demo-doc-generator/            # 前端Demo文档生成器
│   ├── skill.json
│   ├── SKILL.md
│   ├── setup.sh
│   ├── capture/
│   │   ├── skill.json
│   │   ├── SKILL.md
│   │   └── scripts/
│   │       ├── capture.py
│   │       └── requirements.txt
│   ├── figma-capture/             # 新增：Figma/本地图片模式
│   │   ├── skill.json
│   │   └── SKILL.md
│   ├── product-spec/
│   │   ├── skill.json
│   │   └── SKILL.md
│   └── user-guide/
│       ├── skill.json
│       └── SKILL.md
```

**Step 3: 提交**

```bash
git add CLAUDE.md
git commit -m "docs: update CLAUDE.md to reflect figma-capture sub-skill"
```

---

## 任务汇总

| Task | 内容 | 文件 | 类型 |
|------|------|------|------|
| 1 | 创建 figma-capture skill.json | `figma-capture/skill.json` | 新增 |
| 2 | 编写 figma-capture SKILL.md | `figma-capture/SKILL.md` | 新增 |
| 3 | 修改主入口路由逻辑 | `SKILL.md` | 修改 |
| 4 | product-spec source 感知 + 增量更新 | `product-spec/SKILL.md` | 修改 |
| 5 | user-guide source 感知 + 增量更新 | `user-guide/SKILL.md` | 修改 |
| 6 | 更新项目 CLAUDE.md | `CLAUDE.md` | 修改 |
