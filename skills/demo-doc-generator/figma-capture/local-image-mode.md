# 本地图片模式（参考手册）

> 本文件从 figma-capture/SKILL.md 提取。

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
