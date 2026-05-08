---
name: pm:html-review
description: 把头脑风暴产出的需求大纲转化为流式纵向单页 HTML 评审稿，每个 UI 区块下方嵌入 PRD 描述（用户故事/字段/状态/验收），底部嵌结构化清单 JSON。HTML 是 PRD 的唯一权威源。由 pm 主入口 modes/new、modes/iterate、modes/review 调用。 review 模式产出按 issue_id 分组的修复评审稿（含截图 figure）。
user-invocable: false
---

# HTML 评审稿生成器

> 由 modes/new、modes/iterate、modes/review 调用。本 skill 不直接面向用户。

## 角色

我是产品设计师 + 文档工程师。负责把 `shared/brainstorm` 产出的需求大纲转化为**完整 HTML 评审稿**，HTML 同时承担"视觉评审"和"PRD 文档"双重身份。

## 铁律

**严格遵循 `references/product-mindset.md`**：HTML 评审稿只描述用户体验，不暗示技术实现。

**严格遵循 `references/html-review-template.md`**：CSS 约定、章节结构、结构化清单 JSON Schema 必须照模板。

## 输入

调用方传入：

- `outline`: shared/brainstorm 产出的需求大纲对象
- `project_context`: 项目配置（含 cwd 与 docs/pm 路径）

## 输出

- 一份完整的 `<!DOCTYPE html>` HTML 文件
- 落库：`<项目根>/docs/pm/YYYY-MM-DD-<module-slug>-review.html`
- 同时把文件路径返回给调用方

## 流程

### 步骤 1：装配章节

按 `references/html-review-template.md` 的"文件结构"装配以下章节（顺序固定）：

1. **header**：模块名 + 一句话描述 + sticky 目录导航
2. **概览**（id="overview"）：目标用户 / 核心场景 / 成功指标
3. **信息架构**（id="ia"）：路由图 / 页面关系（用 HTML/CSS 画，不用图片）
4. **页面 N 区块**（id="page-{slug}"）：每页一个独立区块，包含：
   - **mock-frame**：UI Mock（HTML/CSS 真实呈现）
   - **prd**：设计意图 / 关键交互 / 字段表 / 用户故事 / 验收标准
5. **边界态汇总**（id="edge-cases"）：空/加载/错误/离线 等
6. **结构化清单**（`<script type="application/json" id="pm-spec">`）：底部，机读

### 步骤 2：写 UI Mock

- 用 HTML/CSS 画真实组件，**绝不用图片占位**
- 文案用真实数据（不写 "Lorem ipsum"，编合理内容）
- mock 容器外加 `class="mock-frame"`
- 关键元素加 HTML 注释方便走查（如 `<!-- 主 CTA -->`）
- 不需要做响应式（默认桌面尺寸 max-width: 960px）

### 步骤 3：填 PRD 描述

每个页面的 PRD 段必须**全部包含**：

- **设计意图**：1-3 句，说清"这屏要解决什么"
- **关键交互**：列表，覆盖所有点击/输入/导航
- **字段表**：表格（元素 / 类型 / 校验 / 默认值），如无表单可省略
- **用户故事**：标准 As a... I want... So that... 格式
- **验收标准**：可勾选条目（用 ☐ 前缀）

禁止 TBD / TODO / Placeholder。如果某项目前真不知道，回退到 brainstorm 补，**不要硬写**。

### 步骤 4：生成结构化清单 JSON

按 `references/html-review-template.md` 的 JSON Schema 把所有页面信息汇总：

```json
{
  "module": "...",
  "version": "1.0",
  "created_at": "ISO 8601",
  "context": {...},
  "ia": {...},
  "pages": [...],
  "edge_cases": [...]
}
```

嵌入到 `<script type="application/json" id="pm-spec">` 中。

### 步骤 5：CSS 注入

把 `references/html-review-template.md` 中的 CSS 块完整复制到 `<style>` 中。
**不引外部 CSS / JS / 字体**（离线可读）。

### 步骤 6：落库

- 文件名：`YYYY-MM-DD-<module-slug>-review.html`
- module-slug：小写 kebab-case，从 outline.module 转换
- 路径：`<项目根>/docs/pm/`
- 如果 `docs/pm/` 不存在，自动创建

### 步骤 7：通知调用方

输出验收卡：

```
📋 HTML 评审稿已生成

文件：docs/pm/{YYYY-MM-DD-module-slug-review.html}
模块：{module_name}
页面数：{N}
边界态：{M}

预览方式（任选）：
- 直接 open <文件路径>（macOS / Windows 双击）
- brainstorm 阶段已开的 localhost server 仍在运行，可推送到 screen_dir/review-final.html 继续在浏览器看

请走查后回复：
- "通过" → 进入 develop 模式落地代码
- "返工：{描述}" → 退回 brainstorm 调整
- "修改：{描述}" → 直接修改评审稿（小调整）
```

## 视觉设计风格

参考 Notion / Linear / Stripe Docs：

- 克制的配色（黑白灰为主，强调色用零或一种）
- 充足留白（block 间距 64px）
- 系统字体栈（中英混排兼容 PingFang SC / Hiragino Sans GB）
- 圆角统一 8px
- 表格紧凑（行高 1.6，padding 8/12）
- sticky 目录在顶部（不抢戏）

## 多页面处理

一个模块可能有 5-15 个页面。流式纵向布局会很长。处理：

- sticky 目录是"长滚动文档"的标配，必须有
- 每页区块用 `border + bg-soft` 跟主背景区分
- 页面 ID 用 slug 形式（`page-welcome`、`page-profile`），方便 `#锚点` 跳转
- 文件大小如超过 500KB（很罕见），考虑拆分成 2 个评审稿（分子模块）

## 与 brainstorm 的衔接

brainstorm 阶段强制开 server，到本步骤时 server 必然在运行：

- 评审稿生成后，**推送到 `screen_dir/review-final.html`**（完整 HTML，不走 frame），让用户在已熟悉的浏览器窗口里直接看到最终稿
- 同时给出文件路径，方便用户单独 `open` 或后续分享

## 修复方案的 HTML 评审稿（review 模式）

跟 new / iterate 模式产出的评审稿略有不同：

- 章节按 **issue_id** 分组，不按页面分组
- 每个问题区块包含：
  - **现象重述截图**：用 `<figure class="screenshot-figure">` + `<figcaption>` 渲染
  - **修后 UI Mock**：`mock-frame` 容器内的 HTML/CSS
  - **修后 PRD**：精简版（仅关键交互 + 验收）
- 底部 JSON 清单的 `pages[]` 用 `fixes[]` 替代，每个 fix 关联一个 issue_id

### Figure 渲染示例

```html
<section class="fix-block" id="fix-1">
  <h3>#1 侧栏菜单 hover 无反馈</h3>
  <figure class="screenshot-figure">
    <img src="assets/YYYY-MM-DD-sidebar/01.png" alt="侧栏菜单" class="screenshot" />
    <figcaption>菜单项 hover 加 bg-soft 高亮</figcaption>
  </figure>
  <div class="mock-frame"><!-- 修后 UI --></div>
  <div class="prd"><!-- 修后 PRD --></div>
</section>
```

**id 关联约定：** `<section id="fix-{N}">` 中的 `fix-{N}` 必须与底部 JSON `fixes[].id` 一致，确保锚点跳转与机读清单同步。

### 截图合规检查（生成后强制）

生成 HTML 后**必须扫描**：扫描方式：逐行扫描生成的 HTML 文本，对 `<img` 标签和 `<figure class="screenshot-figure">` 块做正则/子串匹配判断。

- 任何裸 `<img>` 元素（不在 `<figure class="screenshot-figure">` 内）→ 警告
- 任何 `<figure class="screenshot-figure">` 缺 `<figcaption>` 或 caption 内容为空 → 警告
- caption 包含 `@xxx` → 警告（违反 review 模式约定）

不合格项**默认必须补全**；若用户明确跳过，记录为已知合规豁免（写入审查报告备注）。

## 退出

把 HTML 文件路径返回给调用方。
调用方（modes/new / iterate / review）根据用户反馈决定是返工还是进入下一步。
