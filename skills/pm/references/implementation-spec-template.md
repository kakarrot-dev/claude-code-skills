# 实施文档模板

> 由 `shared/implementation-spec` skill 使用。本文档定义实施文档的**章节结构、必写项、详细程度**。

## 设计原则

1. **开发视角**：组件树、状态、API、路由 —— 用工程师能直接动手的语言
2. **HTML 评审稿是视觉源**：实施文档不重复描述 UI 长什么样，只描述"用什么组件、怎么组织"
3. **不写代码**：实施文档是规格，不是实现。具体代码由 `demo-builder` 写
4. **可勾选**：每个章节的"必写项"必须有内容，禁 TBD / TODO / Placeholder
5. **机读优先**：组件树、API、状态用结构化格式（YAML / 表格），便于 demo-builder 解析

## 文件结构

```markdown
# 实施文档：{模块名}

> 关联评审稿：[../pm/YYYY-MM-DD-<module>-review.html](./YYYY-MM-DD-<module>-review.html)
> 创建日期：YYYY-MM-DD
> 项目：{项目名} · 框架：{从 config.md 读取}

---

## 1. 模块概览

- **路由根路径**：`/...`
- **页面数量**：N 个
- **核心依赖**：列出新增的第三方库（路由库、表单库、UI 库等）
- **不动的现有代码**：列出此模块**不应修改**的现有文件 / 模块

## 2. 组件树

每个页面一棵组件树，YAML 格式：

```yaml
WelcomePage:
  layout: AppShell
  children:
    - Hero:
        props: [title, subtitle, image]
    - CTAButton:
        props: [label, action]
        binding: actions.next
    - SkipLink:
        binding: actions.skip
```

约定：
- 顶层是页面组件名
- `layout` 指定外层布局组件（可省略）
- `children` 是有序数组，每项是子组件
- `props` 列出该组件接收的 prop 名
- `binding` 关联到 actions / fields（见后续章节）

## 3. 状态管理

### 3.1 全局状态

```yaml
auth:
  user: User | null
  token: string | null
onboarding:
  step: number
  completed: string[]
```

### 3.2 每页局部状态

```yaml
WelcomePage:
  - none
ProfilePage:
  - formData: ProfileInput
  - submitting: boolean
  - errors: Record<string, string>
```

### 3.3 状态机（如有）

用 Mermaid stateDiagram 或文本表格描述。

## 4. API 契约

每个接口一行表格：

| Method | Path | Request | Response | 错误码 | 备注 |
|---|---|---|---|---|---|
| POST | /api/onboarding/profile | `ProfileInput` | `User` | 400 / 401 | 提交个人信息 |

### 4.1 数据模型

```typescript
interface ProfileInput {
  name: string;        // 1-50 字
  avatar?: string;     // URL，可选
  birthday?: string;   // ISO 8601 date
}

interface User {
  id: string;
  name: string;
  ...
}
```

接口暂时没接通时，**必须**给出 mock 实现的指引（返回什么、延迟多少）。

## 5. 路由表

```yaml
- path: /onboarding/welcome
  component: WelcomePage
  guard: requireAuth
- path: /onboarding/profile
  component: ProfilePage
  guard: requireAuth
- path: /onboarding/done
  component: DonePage
  redirect_after: /dashboard
```

## 6. 字段定义

汇总评审稿所有页面的字段，去重，给出**类型 + 校验 + 默认值 + 来源页面**。

| 字段 | 类型 | 校验 | 默认值 | 出现页面 |
|---|---|---|---|---|
| name | string | required, 1-50 | - | ProfilePage |
| avatar | string (URL) | optional, 图片 | - | ProfilePage |

## 7. 边界态实现

对评审稿"边界态汇总"中的每一项给出实现指引：

| 状态 | 触发条件 | 视觉表现（HTML 评审稿哪一段） | 实现要点 |
|---|---|---|---|
| 空状态 | profile 未填写 | §3.2 / 空态卡片 | 用 EmptyState 组件，CTA 跳到 /onboarding |
| 加载态 | API 请求中 | §3.2 / Skeleton 区域 | 表单按钮 disabled + Spinner |
| 错误态 | API 4xx/5xx | §3.2 / Toast 区域 | useErrorToast hook |

## 8. 视觉对照表

把 HTML 评审稿的关键样式抽出来，告诉 demo-builder "用什么 token / class"：

| 评审稿元素 | 视觉特征 | demo 实现建议 |
|---|---|---|
| 主 CTA | 黑底白字、圆角 8px、padding 12/24 | `<Button variant="primary">` 或 Tailwind `bg-zinc-900 text-white rounded-lg px-6 py-3` |
| 卡片容器 | 白底、border 1px、圆角 8px | `<Card>` 或 `border rounded-lg bg-white` |

## 9. 实现顺序建议

按风险从高到低排：

1. {组件 / 接口 / 页面}（理由）
2. ...

## 10. 验收对照

把评审稿"验收标准"逐条搬过来，标注"在哪个文件 / 测试中验证"：

| 验收条目 | 实现位置 | 测试位置 |
|---|---|---|
| ☐ 显示欢迎语 | WelcomePage.tsx | WelcomePage.test.tsx |
| ☐ CTA 可点击 | WelcomePage.tsx | WelcomePage.test.tsx |

---
```

## 必写项 vs 可省略

**必写**：
- 模块概览
- 组件树
- 状态管理（如完全无状态可写"无"）
- API 契约（如纯前端无 API 可写"无"）
- 路由表
- 字段定义
- 边界态实现
- 验收对照

**可省略**：
- 状态机（仅复杂状态流需要）
- 视觉对照表（如评审稿样式很标准可省）
- 实现顺序建议（小模块可省）

## 命名与持久化

- 文件名：`YYYY-MM-DD-<module-slug>-spec.md`
- 与 HTML 评审稿同名同目录：`项目根/docs/pm/`

## 自检

写完后检查：

- 是否每个章节都有内容（无 TBD）？
- 组件树和评审稿的页面是否一一对应？
- 字段定义是否覆盖了评审稿所有表单元素？
- 边界态实现是否覆盖了评审稿"边界态汇总"所有项？
- 验收对照是否覆盖了评审稿所有"验收标准"条目？

任一不对应 → 退回 brainstorm 或 html-review 补齐，不在 spec 里硬编。

---

> 来源：`docs/plans/2026-05-06-pm-redesign.md` § 5
