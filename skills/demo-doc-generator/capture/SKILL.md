---
name: demo-doc-generator:capture
description: 对 localhost 页面执行自动探测、识别可交互元素、智能分组和分层截图，输出 manifest.json。由主入口路由调用。
user-invocable: false
---

# 页面探测与截图

## 职责

访问本地前端页面 → 识别所有可交互元素 → 智能分析分组 → 制定截图计划 → 分层执行截图 → 输出结构化清单

## 脚本位置

截图脚本: `skills/demo-doc-generator/capture/scripts/capture.py`

**`{skill_dir}` 获取方式：** 此 SKILL.md 文件所在目录的上一级，即 `skills/demo-doc-generator`。Claude 在执行时，根据此 SKILL.md 的实际加载路径推导。例如，如果 SKILL.md 位于 `/Users/xxx/Developer/skillsets/skills/demo-doc-generator/capture/SKILL.md`，则 `{skill_dir}` = `/Users/xxx/Developer/skillsets/skills/demo-doc-generator`。

**`{project_dir}` 获取方式：** 用户当前工作目录（即 Claude Code 的 cwd）。

## 执行流程

### 阶段 A: 页面探测

**输入:** 用户提供的 URL（如 `http://localhost:3000`）

**执行:**
```bash
{skill_dir}/.venv/bin/python3 {skill_dir}/capture/scripts/capture.py discover \
  --url {url} \
  --output {project_dir}/demo-docs/screenshots/discovery.json \
  --viewport 1440x900 \
  [--storage-state {project_dir}/demo-docs/screenshots/auth.json]  # 如果用户在 Step 2 中执行了登录
```

**输出:** `discovery.json`，包含页面上所有可交互元素的结构化信息

### 阶段 B: 智能分析（Claude 负责）

读取 `discovery.json`，执行以下分析：

#### B1: 模块发现

从 DOM 结构中识别页面的各个功能模块/区域，基于：
- HTML5 语义标签（header, nav, main, aside, footer）
- ARIA landmarks
- data-section / data-module 属性
- 视觉布局分区（位置聚类）

用 `AskUserQuestion` 卡片列出发现的模块，供用户选择要处理的模块（支持多选）。

#### B2: 元素分组与优先级

对用户选中模块内的元素进行分析：

1. **分组归类**
   - 按所属模块/区域分组
   - 同一组内按位置排序

2. **优先级判定**
   - 主要操作按钮（提交/保存/确认）→ 必截，含前后对比
   - 导航/切换类（Tab/菜单）→ 必截，展示切换效果
   - 表单输入类（输入框/下拉/开关）→ 截聚焦态 + 错误态
     - **如果 discovery.json 中该元素有 `inputMeta` 字段，须原样透传到 plan.json 的对应 element 中**
   - 辅助操作（重置/取消/关闭）→ 简单截一张
   - 重复性元素（列表中每行的按钮）→ 只截一个代表

3. **去重**
   - 文案相同且类型相同的元素只保留一个
   - 列表行中重复的操作按钮只保留第一个

#### B3: 业务流程识别

通过元素的上下文关系推断业务流程：
- 表单区域中的输入框 + 提交按钮 = 表单提交流程
- Tab 导航 = 切换浏览流程
- 多步骤操作序列 = 向导流程

#### B4: 输出截图计划

将分析结果组织为截图计划 JSON，**使用 Write 工具写入到 `{project_dir}/demo-docs/screenshots/plan.json`**。

结构如下：

```json
{
  "overview": [
    {"filename": "page-full.png", "type": "full_page", "description": "页面长截图"},
    {"filename": "page-1440x900.png", "type": "viewport", "description": "桌面视口截图"},
    {"filename": "module-xxx-region.png", "type": "region", "selector": "#xxx", "description": "xxx模块区域"}
  ],
  "elements": [
    {
      "name": "btn-submit",
      "selector": "#submit-btn",
      "text": "提交",
      "interactionType": "click",
      "region": "main-form",
      "states": [
        {"name": "hover", "action": "hover"},
        {"name": "disabled", "action": "none"}
      ]
    },
    {
      "name": "input-username",
      "selector": "#username",
      "text": "",
      "interactionType": "input",
      "region": "main-form",
      "inputMeta": {
        "inputType": "text",
        "name": "username",
        "autocomplete": "username",
        "label": "用户名",
        "required": true,
        "maxlength": 20,
        "minlength": 3,
        "pattern": null,
        "min": null,
        "max": null,
        "step": null,
        "title": "",
        "inputMode": "",
        "fieldCategory": "username"
      },
      "states": [
        {"name": "focus", "action": "focus"}
      ]
    }
  ],
  "interactions": [
    {
      "name": "btn-submit",
      "selector": "#submit-btn",
      "text": "提交订单",
      "action": "click",
      "description": "点击提交按钮后显示成功提示",
      "requiresReload": true
    }
  ],
  "flows": [
    {
      "name": "flow-register",
      "description": "用户注册流程",
      "steps": [
        {"name": "click-register", "selector": "#register-btn", "action": "click", "description": "点击注册按钮"},
        {"name": "fill-form", "selector": "#email-input", "action": "input", "inputValue": "user@example.com", "description": "填写邮箱"},
        {"name": "submit", "selector": "#submit-btn", "action": "click", "description": "提交注册"}
      ]
    }
  ]
}
```

用 `AskUserQuestion` 展示截图计划摘要，用户确认后继续。

### 阶段 C: 执行截图

**执行:**
```bash
{skill_dir}/.venv/bin/python3 {skill_dir}/capture/scripts/capture.py capture \
  --url {url} \
  --plan {project_dir}/demo-docs/screenshots/plan.json \
  --output {project_dir}/demo-docs/screenshots \
  --viewport 1440x900 \
  [--storage-state {project_dir}/demo-docs/screenshots/auth.json]  # 如果用户在 Step 2 中执行了登录
```

### 阶段 D: 结果确认

截图完成后，展示 manifest.json 摘要：
- 截图总数
- 各分类数量
- 发现的业务流程

用 `AskUserQuestion` 确认截图结果，用户确认后返回主入口继续文档生成。

## 输出产物

```
{project_dir}/demo-docs/screenshots/
├── overview/              全局截图
├── elements/              元素标注截图
├── interactions/          交互前后截图
├── flows/                 流程串联截图
│   └── flow-xxx/
│       ├── step-01-xxx.png
│       └── step-02-xxx.png
├── discovery.json         探测结果（中间产物）
├── plan.json              截图计划（中间产物）
└── manifest.json          结构化截图清单（最终产物）
```

**manifest.json 中 screenshots 字段统一为数组格式：**

```json
"screenshots": [
  {"name": "highlight", "path": "elements/btn-submit-highlight.png"},
  {"name": "hover", "path": "elements/btn-submit-hover.png"}
]
```

对于 interactions 类：
```json
"screenshots": [
  {"name": "before", "path": "interactions/btn-submit-before.png"},
  {"name": "after", "path": "interactions/btn-submit-after.png"}
]
```

**对于含 `inputMeta` 的元素，manifest.json 中透传该字段：**

```json
{
  "category": "elements",
  "name": "input-username",
  "selector": "#username",
  "text": "",
  "interactionType": "input",
  "region": "main-form",
  "inputMeta": {
    "inputType": "text",
    "name": "username",
    "autocomplete": "username",
    "label": "用户名",
    "required": true,
    "maxlength": 20,
    "minlength": 3,
    "pattern": null,
    "fieldCategory": "username"
  },
  "screenshots": [
    {"name": "highlight", "path": "elements/input-username-highlight.png"},
    {"name": "focus", "path": "elements/input-username-focus.png"}
  ]
}
```

## 注意事项

- 脚本以 headless 模式运行，不弹出浏览器窗口
- 页面加载超时默认 30 秒，超时后降级使用 domcontentloaded
- 交互截图后如需恢复页面状态，会重新加载页面
- 所有截图为 PNG 格式
