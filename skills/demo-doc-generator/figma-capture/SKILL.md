---
name: demo-doc-generator:figma-capture
description: 从 Figma 设计稿或本地设计图提取页面结构和截图，输出与 capture 兼容的 manifest.json。由主入口路由调用。
user-invocable: false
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

**D3: 预览截图并生成下载清单**

对 plan.json 中的每个条目（排除 `changeType: "unchanged"`），调用 `get_screenshot` 预览，同时记录每张截图的**期望保存路径**。

预览完成后，先用 Bash 创建所有需要的目录：

```bash
mkdir -p {project_dir}/demo-docs/screenshots/overview
mkdir -p {project_dir}/demo-docs/screenshots/elements
mkdir -p {project_dir}/demo-docs/screenshots/flows/{flow-name}
```

然后向用户展示**截图下载清单**，格式如下：

```
📥 请下载以下截图到对应路径：

全局截图：
  1. {Frame 名称} → demo-docs/screenshots/overview/{frame-name}-full.png

元素截图：
  2. {元素名} → demo-docs/screenshots/elements/{element-name}.png
  3. {元素名}-{状态} → demo-docs/screenshots/elements/{element-name}-{state}.png

流程截图：
  4. {步骤名} → demo-docs/screenshots/flows/{flow-name}/step-{NN}-{step-name}.png

共 {N} 张，下载完成后请告诉我图片所在路径（如果路径与上述一致可直接说"已完成"）。
```

**提示规则：**
- 每张截图标注序号，方便用户对照
- 期望路径是建议，用户可以放在其他位置
- 如果用户提供了不同的路径，后续 manifest 中使用用户实际提供的路径

### ⏸ 确认节点: 等待用户下载截图

用 `AskUserQuestion` 确认：

- 已按清单下载到指定路径
- 已下载但路径不同（请提供实际路径）
- 部分截图跳过（请说明跳过哪些）

**用户响应处理：**

| 用户响应 | 处理方式 |
|---------|---------|
| "已完成" / 选择"已按清单下载" | 用 Glob 验证期望路径下文件是否存在，存在则继续 |
| 提供了不同路径 | 更新对应条目的截图路径，继续 |
| 提供了一个文件夹路径 | 用 Glob 扫描文件夹内图片，按文件名匹配清单条目，自动映射路径 |
| 部分跳过 | 跳过的条目在 manifest 中标记 `"screenshots": []`，文档生成时该条目不插入截图 |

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
