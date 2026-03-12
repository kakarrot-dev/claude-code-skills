---
name: demo-doc-generator
description: 对前端 Demo 页面进行自动探测和分层截图，生成产品文档和用户操作说明，支持 localhost/Figma/本地设计图三种输入源。当需要截图生成文档、写产品说明书、做用户手册、或从页面生成操作指南时使用。
---

# 前端 Demo 文档生成器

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

## 子 Skill 团队

| 子 Skill | 职责 | 适用输入源 | SKILL.md 位置 |
|----------|------|-----------|---------------|
| capture | 页面探测 + 分层截图 | localhost URL | `capture/SKILL.md` |
| figma-capture | 设计稿结构提取 + 截图 | Figma URL / 本地设计图 | `figma-capture/SKILL.md` |
| product-spec | 产品文档生成 | 所有（消费 manifest.json） | `product-spec/SKILL.md` |
| user-guide | 用户操作说明生成 | 所有（消费 manifest.json） | `user-guide/SKILL.md` |

**重要:** 子 skill 不通过 Skill tool 嵌套调用，而是直接读取对应 `子skill/SKILL.md` 文件并在当前上下文中就地执行。

## 启动流程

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

### Step 2: 检查是否需要登录（仅 localhost 模式）

> 此步骤仅在 localhost 模式下执行。Figma 模式和本地图片模式跳过此步骤。

用 `AskUserQuestion` 询问用户：

- 页面无需登录，直接访问（默认）
- 页面需要登录（将打开浏览器窗口让你手动登录）

如果用户选择"需要登录"：

1. 执行登录命令：
```bash
{skill_dir}/.venv/bin/python3 {skill_dir}/capture/scripts/capture.py login \
  --url {url} \
  --storage-state {project_dir}/demo-docs/screenshots/auth.json
```

2. 脚本会打开有头浏览器，用户手动完成登录
3. 检测到页面跳转后自动保存登录态到 `auth.json`
4. 后续所有 discover / capture 命令都需要加上 `--storage-state {project_dir}/demo-docs/screenshots/auth.json` 参数

### Step 3: 检查已有截图

检查当前项目目录下是否已有 `demo-docs/screenshots/manifest.json`：

- **有 manifest.json** → 用 `AskUserQuestion` 询问：
  - 增量更新 — 仅更新变化部分（对比新旧设计，只重新截图和更新变化的模块）
  - 基于已有截图生成文档（跳过截图阶段）
  - 重新截图并生成文档（覆盖已有截图）

- **无 manifest.json** → 直接进入截图阶段

### Step 4: 确定输出内容

用 `AskUserQuestion` 询问要生成哪些文档：
- 全部生成（产品文档 + 用户操作说明）
- 只生成产品文档
- 只生成用户操作说明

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

### ⏸ 确认节点 2: 截图计划

展示截图计划摘要：
```
截图计划:
· 全局截图: N 张
· 元素截图: N 张（M 个元素）
· 交互截图: N 张（M 个交互）
· 流程截图: N 张（M 个流程）
· 预计截图总数: N 张
```

用户确认后执行截图。

截图完成后展示结果摘要。

### ⏸ 确认节点 3: 截图结果

展示截图结果：
```
截图完成:
· 实际截图: N 张
· 输出目录: demo-docs/screenshots/
· manifest.json 已生成
```

### 阶段 2: 产品文档生成

如果用户选择了生成产品文档：

1. 读取 `product-spec/SKILL.md`
2. 读取 `demo-docs/screenshots/manifest.json`
3. 逐一阅读相关截图（使用 Read 工具读取图片）
4. 按 SKILL.md 中定义的文档结构生成 `demo-docs/product-spec.md`
5. 展示文档摘要

### 阶段 3: 用户操作说明生成

如果用户选择了生成用户操作说明：

1. 读取 `user-guide/SKILL.md`
2. 读取 `demo-docs/screenshots/manifest.json`（复用已读取的数据）
3. 逐一阅读相关截图
4. 按 SKILL.md 中定义的文档结构生成 `demo-docs/user-guide.md`
5. 展示文档摘要

### 完成

展示最终摘要：
```
文档生成完成!
· 截图: demo-docs/screenshots/ ({N} 张)
· 产品文档: demo-docs/product-spec.md ({X} 字)
· 用户指南: demo-docs/user-guide.md ({Y} 字)
```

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

## 注意事项

- **localhost 模式：** 首次使用前需运行 `setup.sh` 安装 Playwright 和 Chromium，确保目标页面的本地开发服务已启动
- **Figma 模式：** 需预先配置 Figma MCP Server（`claude mcp add --transport http figma https://mcp.figma.com/mcp --scope user`）
- **本地图片模式：** 建议按 `{序号}-{页面名}.png` 格式命名设计图
- 截图和文档统一输出到当前项目的 `demo-docs/` 目录
- 增量更新时旧版 manifest 自动备份，支持回溯
- 从设计稿推断的表单校验规则会标注"推测"，区别于 localhost 模式的精确提取
