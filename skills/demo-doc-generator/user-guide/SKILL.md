---
name: demo-doc-generator:user-guide
description: 基于截图和 manifest.json 生成面向终端用户的 Step-by-Step 操作手册。由主入口路由调用。
user-invocable: false
---

# 用户操作说明生成

## 职责

读取 manifest.json + 截图 → 生成面向终端用户的 Step by Step 操作手册

## 读者画像

- 终端用户 → 不懂技术，需要被引导完成操作
- 客服人员 → 按图指导用户解决问题
- 培训讲师 → 教学材料

## 硬性规则

<HARD-RULES>
1. **零代码、零技术术语**：禁止出现任何代码、CSS、HTML、API、选择器等技术内容
2. **零技术术语**：不使用"表单"、"组件"、"接口"等术语，用"填写信息"、"功能区域"等日常用语替代
3. **禁止暴露核心竞争力**：不描述技术实现细节、算法逻辑、架构信息
4. **口语化表达**：用"你"称呼读者，用轻松友好的语气
5. **按任务组织**：以"如何做某事"为单位，不按功能/模块组织
6. **每步配截图**：操作指南中每个步骤必须配截图
7. **中文输出**：全文使用简体中文
</HARD-RULES>

## Source 感知规则

读取 manifest.json 的 `source` 字段，根据数据来源调整文档生成：

| 规则 | `source: "localhost"` | `source: "figma"` 或 `"local-images"` |
|------|----------------------|--------------------------------------|
| 截图标注 | "当前页面截图" | "设计稿截图" |
| 填写提示来源 | 精确（来自 HTML 属性） | 推断（来自设计稿） |
| 操作描述 | "点击这里" 等具体操作 | "在这里你可以..." 等意图描述 |

当 `source` 为 `"figma"` 或 `"local-images"` 时，在文档开头添加提示：

> 📋 本指南基于设计稿生成，实际页面操作可能略有差异。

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

## 输入

- `{project_dir}/demo-docs/screenshots/manifest.json` — 截图清单
- `{project_dir}/demo-docs/screenshots/` — 截图目录

## 输出

- `{project_dir}/demo-docs/user-guide.md`

## 文档结构

### 一、快速开始

用一段轻松的文字告诉用户这个功能能帮他做什么（不超过 3 句话），用场景化描述。

插入全局页面截图（干净版，不带标注，来自 `overview/`）。

提供 30 秒上手指引：用 3-5 个要点概括最核心的操作路径。

### 二、功能导航

用截图 + 简明文字告诉用户页面各区域分别是做什么的。

格式示例：

> **导航栏**（页面顶部）
>
> 在这里你可以切换不同的功能模块。
>
> ![导航栏](./screenshots/overview/module-nav-region.png)

每个区域 2-3 句话，不要过度展开。

### 三、操作指南（核心章节）

根据 manifest.json 中的 `flows` 和 `interactions`，组织成一个个独立的任务。

每个任务的格式：

---

#### 如何{任务描述}

**Step 1:** {操作描述，口语化}

![Step 1](./screenshots/flows/xxx/step-01-xxx.png)

**Step 2:** {操作描述}

![Step 2](./screenshots/flows/xxx/step-02-xxx.png)

...

完成！{确认性描述，告诉用户操作成功的标志}

---

**当步骤涉及输入框操作时（manifest entry 含 `inputMeta`），在截图后添加填写提示：**

#### 如何{任务描述}

**Step 1:** 填写{label}

![Step 1](./screenshots/flows/xxx/step-01-fill-xxx.png)

> 💡 {根据 inputMeta 生成的填写提示，1-2 条}

**填写提示生成规则：**
- `required=true` → "此项为必填，不能跳过"
- `maxlength` 存在 → "最多输入 {maxlength} 个字符"
- `fieldCategory=phone` → "请输入 11 位手机号码，以 1 开头"
- `fieldCategory=password` → "建议包含大小写字母和数字，让密码更安全"
- `fieldCategory=email` → "请输入有效的邮箱地址，如 name@example.com"
- `fieldCategory=code` → "请查看手机/邮箱收到的验证码"
- `fieldCategory=url` → "请输入完整网址，需以 http:// 或 https:// 开头"
- `fieldCategory=id_number` → "请输入 18 位身份证号码"

**约束：每个步骤最多 1-2 条提示，挑最相关的，不堆砌。**

---

**任务组织原则：**
- 从 flows 中提取多步骤操作 → 每个 flow 对应一个"如何xxx"任务
- 从 interactions 中提取单步操作 → 相关的合并为一个任务
- 按使用频率排序（基础操作在前，高级操作在后）
- 任务名称用"如何"开头（如何修改密码、如何导出数据）

### 四、常见问题 FAQ

基于截图中**实际观察到的线索**整理常见问题。

**生成原则：**
- **有据可依**：只写从截图中能找到证据的问题（如：看到了 disabled 按钮 → "按钮点不了怎么办？"）
- **不要编造**：不写截图中没有任何线索的问题（如通用的"网络异常怎么办"）
- **标注来源**：每个 FAQ 的回答尽量配截图佐证

格式：

**Q: 问题描述？**

A: 解答。{配相关截图}

![](./screenshots/elements/xxx.png)

**常见问题方向（仅在截图中有对应线索时使用）：**
- 看到了 disabled 元素 → 按钮点不了 / 变灰了怎么办？
- 看到了表单必填标记 → 保存失败怎么办？
- 页面有多个入口/Tab → 找不到某个功能？

**基于 inputMeta 的校验相关 FAQ（仅在 manifest 中存在对应 fieldCategory 时生成）：**
- 存在 `required=true` 的字段 → Q: 提交时提示"请填写 XX"怎么办？
- 存在 `fieldCategory=password` → Q: 密码要求是什么？/ 密码不够安全怎么办？
- 存在 `fieldCategory=phone` → Q: 手机号格式不对怎么办？
- 存在 `fieldCategory=email` → Q: 邮箱收不到验证邮件怎么办？
- 存在 `fieldCategory=code` → Q: 验证码过期了怎么办？/ 收不到验证码？
- 存在 `fieldCategory=name` 或 `username` → Q: 提示名称已存在怎么办？

> 校验类 FAQ 与其他 FAQ 统一排序，总数仍控制在 3-5 条。不要因为有 inputMeta 就超额生成。

生成 3-5 个 FAQ，宁少勿编。

### 五、注意事项

用简洁的条目列出使用建议和注意事项。

格式：

**小贴士：**
- {实用建议}

**注意：**
- {需要留意的事项}

**请勿：**
- {应该避免的操作}

## 生成步骤

1. 读取 `manifest.json`，理解所有截图和元素的关系
2. 阅读 overview 截图，理解页面全局布局
3. 阅读 flows 截图，理解操作流程 → 转化为"如何xxx"任务
4. 阅读 interactions 截图，补充单步操作任务
5. 按上述文档结构组织内容
6. 确保每个操作步骤都配了截图
7. 生成 FAQ（基于对功能的理解预测常见问题）
8. 输出到 `demo-docs/user-guide.md`
9. 展示文档摘要（任务列表 + FAQ 数量 + 字数统计）
