# HTML 评审稿模板与规范

> 由 `shared/html-review` skill 使用。本文档定义评审稿的**结构、CSS 约定与机读清单格式**。

## 设计原则

1. **流式纵向**：自上而下排列，浏览器自然滚动，不分屏不分页
2. **每页一区块**：每个 UI 页对应一个独立区块，包含 mock + PRD 描述
3. **PRD 嵌入式**：用户故事、字段、状态、验收标准全部嵌在对应页区块下方
4. **结构化清单**：底部嵌 JSON `<script>`，给 implementation-spec 直读
5. **完整 HTML 文档**：`<!DOCTYPE html>` 开头，自带所有 CSS，不依赖 brainstorming frame
6. **离线可读**：不引外部 CSS / JS / 字体（必要时用 base64 内嵌）

## 文件结构

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>{module-name} · 产品评审稿</title>
  <style>/* 见下方 CSS 约定 */</style>
</head>
<body>
  <header class="review-header">
    <h1>{模块名}</h1>
    <p class="subtitle">{一句话描述}</p>
    <nav class="toc">
      <a href="#overview">概览</a>
      <a href="#ia">信息架构</a>
      <a href="#page-{id}">页面 N</a>
      <a href="#edge-cases">边界态</a>
    </nav>
  </header>

  <section id="overview" class="block">
    <h2>1. 概览</h2>
    <div class="overview-grid">
      <div><strong>目标用户</strong>：{...}</div>
      <div><strong>核心场景</strong>：{...}</div>
      <div><strong>成功指标</strong>：{...}</div>
    </div>
  </section>

  <section id="ia" class="block">
    <h2>2. 信息架构</h2>
    <div class="ia-diagram"><!-- HTML/CSS 画的导航/路由图 --></div>
  </section>

  <section id="page-welcome" class="block page-block">
    <h2>3.1 欢迎页</h2>

    <div class="mock-frame">
      <!-- UI Mock：HTML/CSS 真实呈现，不用图片 -->
    </div>

    <div class="prd">
      <h3>设计意图</h3>
      <p>{这屏要解决什么问题}</p>

      <h3>关键交互</h3>
      <ul>
        <li>{交互 1}</li>
        <li>{交互 2}</li>
      </ul>

      <h3>字段与状态</h3>
      <table class="fields-table">
        <thead><tr><th>元素</th><th>类型</th><th>校验</th><th>默认值</th></tr></thead>
        <tbody><!-- 字段行 --></tbody>
      </table>

      <h3>用户故事</h3>
      <blockquote class="user-story">
        As a {角色}, I want {能力}, so that {目的}.
      </blockquote>

      <h3>验收标准</h3>
      <ul class="acceptance">
        <li>☐ {条目 1}</li>
        <li>☐ {条目 2}</li>
      </ul>
    </div>
  </section>

  <!-- 更多页面区块 -->

  <section id="edge-cases" class="block">
    <h2>N. 边界态汇总</h2>
    <div class="edge-grid">
      <div class="edge-item"><h4>空状态</h4><p>{...}</p></div>
      <div class="edge-item"><h4>加载态</h4><p>{...}</p></div>
      <div class="edge-item"><h4>错误态</h4><p>{...}</p></div>
      <div class="edge-item"><h4>离线态</h4><p>{...}</p></div>
    </div>
  </section>

  <script type="application/json" id="pm-spec">
  {
    "module": "...",
    "version": "1.0",
    "pages": [...],
    "edge_cases": [...]
  }
  </script>
</body>
</html>
```

## CSS 约定

设计风格：**克制、轻量、易读**。模仿 Notion / Linear / Stripe Docs 的风格。

```css
:root {
  --bg: #ffffff;
  --bg-soft: #fafafa;
  --border: #e4e4e7;
  --text: #18181b;
  --text-muted: #71717a;
  --accent: #18181b;
  --success: #10b981;
  --warning: #f59e0b;
  --error: #ef4444;
  --radius: 8px;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC",
               "Hiragino Sans GB", sans-serif;
  color: var(--text);
  background: var(--bg);
  max-width: 960px;
  margin: 0 auto;
  padding: 40px 24px 120px;
  line-height: 1.6;
}

.review-header {
  border-bottom: 1px solid var(--border);
  padding-bottom: 24px;
  margin-bottom: 40px;
}

.toc {
  position: sticky;
  top: 0;
  background: var(--bg);
  padding: 12px 0;
  border-bottom: 1px solid var(--border);
  display: flex;
  gap: 16px;
  font-size: 13px;
}

.toc a {
  color: var(--text-muted);
  text-decoration: none;
}

.toc a:hover {
  color: var(--accent);
}

.block {
  margin: 64px 0;
}

.page-block {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 32px;
  background: var(--bg-soft);
}

.fix-block {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 32px;
  background: var(--bg-soft);
  margin: 64px 0;
}

.fix-block h3 {
  margin-top: 0;
  margin-bottom: 16px;
  font-size: 18px;
}

.mock-frame {
  background: white;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px;
  margin: 24px 0;
}

.prd h3 {
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--text-muted);
  margin-top: 24px;
  margin-bottom: 8px;
}

.fields-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.fields-table th,
.fields-table td {
  text-align: left;
  padding: 8px 12px;
  border-bottom: 1px solid var(--border);
}

.fields-table th {
  background: var(--bg-soft);
  font-weight: 600;
}

.user-story {
  border-left: 3px solid var(--accent);
  padding-left: 16px;
  color: var(--text-muted);
  font-style: italic;
}

.acceptance {
  list-style: none;
  padding: 0;
}

.acceptance li {
  padding: 6px 0;
  font-size: 14px;
}

.edge-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
}

.edge-item {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 16px;
}

.edge-item h4 {
  margin-top: 0;
  font-size: 13px;
  color: var(--text-muted);
}

.screenshot-figure {
  margin: 16px 0;
}

.screenshot-figure .screenshot {
  max-width: 100%;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  display: block;
}

.screenshot-figure figcaption {
  margin-top: 6px;
  font-size: 13px;
  color: var(--text-muted);
  line-height: 1.5;
  text-align: left;
}
```

### review 模式专用：截图区块

每个修复区块（fix-block）内必须用以下结构嵌入截图（生成时删除占位注释）：

```html
<figure class="screenshot-figure">
  <img class="screenshot" src="assets/2026-05-08-strategy/01.png" alt="" />
  <figcaption>策略列表 状态标签错位</figcaption>
</figure>
```

## 结构化清单 JSON Schema

底部 `<script type="application/json" id="pm-spec">` 必须遵循以下结构：

**字段适用模式：**
- `pages[]`：`new` / `iterate` 模式必填
- `fixes[]`：`review` 模式必填（章节按问题分组而非页面）
- 同一份评审稿不同时使用 `pages` 与 `fixes`

```json
{
  "module": "string",
  "version": "string",
  "created_at": "ISO 8601 datetime",
  "context": {
    "target_users": "string",
    "core_scenario": "string",
    "success_metric": "string"
  },
  "ia": {
    "root_route": "string",
    "navigation_type": "tabs | sidebar | top-nav | none",
    "pages": ["string", ...]
  },
  "pages": [
    {
      "id": "string",
      "name": "string",
      "route": "string",
      "components": ["string", ...],
      "states": ["string", ...],
      "fields": [
        {
          "name": "string",
          "type": "string",
          "validation": "string",
          "default": "any"
        }
      ],
      "actions": [
        {
          "id": "string",
          "type": "navigation | submit | modal | api-call | local",
          "target": "string",
          "trigger": "string"
        }
      ],
      "user_story": "string",
      "acceptance": ["string", ...]
    }
  ],
  "fixes": [
    {
      "id": "string",
      "issue_id": "string",
      "title": "string",
      "screenshot": {
        "src": "string (相对 HTML 文件的路径，如 assets/2026-05-08-strategy/01.png)",
        "caption": "string (≤ 25 字，{对象} {问题或修复动作})"
      },
      "fix_description": "string",
      "acceptance": ["string", ...]
    }
  ],
  "edge_cases": [
    {
      "type": "empty | loading | error | offline | permission",
      "scope": "string",
      "behavior": "string"
    }
  ]
}
```

## UI Mock 规范

- 用 HTML/CSS 画真实组件，**不用图片占位**
- 文案用真实数据（不写 "Lorem ipsum"，可以编合理内容）
- 不需要做响应式（评审稿默认桌面尺寸）
- 不要做交互（hover 效果可以但不必要）
- 给关键元素加注释（`<!-- 主 CTA -->`）方便走查

## 命名

- 文件名：`YYYY-MM-DD-<module-slug>-review.html`
- module-slug：小写 kebab-case
- 例：`2026-05-06-user-onboarding-review.html`

## 持久化

- 评审稿入仓：项目根的 `docs/pm/`
- 头脑风暴中间产物（含 brainstorming server 临时 HTML）：`.superpowers/brainstorm/`（gitignore）

---

> 来源：`docs/plans/2026-05-06-pm-redesign.md` § 4
