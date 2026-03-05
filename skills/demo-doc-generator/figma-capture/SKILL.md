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

对识别为 `input` 类型的组件，从设计信息推断 inputMeta（inputType、label、required、fieldCategory 等）。所有推断字段标注 `"confidence": "inferred"`。

推断规则和 fieldCategory 详见 [incremental-detection.md](incremental-detection.md)

**B4: 业务流程推断**

从 Frame 的命名和排列顺序推断业务流程：
- Frame 名含 "Step"/"步骤" 编号 → 多步骤流程
- 多个相关 Frame（如 "登录-默认"、"登录-填写中"、"登录-成功"）→ 状态流转
- 原型连接（如有）→ 页面间跳转流程

**B5: 输出 discovery.json**

将分析结果输出为 `discovery.json`，包含 source、pages、elements、stats 等字段。

discovery.json 格式和 inputMeta 字段格式详见 [incremental-detection.md](incremental-detection.md)

### Phase C: 增量检测

检查是否存在已有 manifest.json，如有则对比新旧数据标记 changeType（added/modified/unchanged/removed），展示变更摘要后确认。

增量检测详见 [incremental-detection.md](incremental-detection.md)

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

本地图片模式详见 [local-image-mode.md](local-image-mode.md)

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
