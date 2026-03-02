# demo-doc-generator 输入框校验规则增强 — 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 增强 capture.py 采集输入框 HTML 校验属性并自动分类字段类型，在 product-spec 和 user-guide 中生成通用+差异化校验规则文档。

**Architecture:** capture.py 的 `discover_elements()` 增加 `inputMeta` 字段采集（12 个 HTML 属性 + fieldCategory 分类），数据通过 discovery.json → plan.json → manifest.json 透传，product-spec 新增"表单校验规则"章节，user-guide 在步骤中嵌入填写提示并补充校验 FAQ。

**Tech Stack:** Python (Playwright), Markdown (SKILL.md prompt templates)

**设计文档:** `docs/plans/2026-03-02-demo-doc-generator-input-validation-design.md`

---

### Task 1: capture.py — 增加 inputMeta 采集

**Files:**
- Modify: `skills/demo-doc-generator/capture/scripts/capture.py:26-178` (`discover_elements` 函数)

**Step 1: 在 discover_elements() 中添加 inputMeta 采集逻辑**

在 `results.push({...})` 之前（约第 156 行），添加 `getInputMeta` 函数和 `getFieldCategory` 函数。对 `interactionType === 'input'` 或 `tag === 'select'` 或 `tag === 'textarea'` 的元素，额外采集 `inputMeta` 对象。

在 JavaScript evaluate 块内、`getRegion` 函数之后、`results.push` 之前，添加：

```javascript
// 获取关联 label 文本
const getLabel = (el) => {
    // 1. <label for="id"> 关联
    if (el.id) {
        const label = document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
        if (label) return label.textContent.trim().substring(0, 50);
    }
    // 2. 父级 <label> 包裹
    const parentLabel = el.closest('label');
    if (parentLabel) {
        const text = parentLabel.textContent.trim().substring(0, 50);
        // 排除输入框自身的文本
        const inputText = (el.value || el.textContent || '').trim();
        return text.replace(inputText, '').trim() || text;
    }
    // 3. aria-label
    if (el.getAttribute('aria-label')) return el.getAttribute('aria-label');
    // 4. placeholder 兜底
    return el.getAttribute('placeholder') || '';
};

// 字段分类
const getFieldCategory = (el) => {
    const type = (el.getAttribute('type') || '').toLowerCase();
    const name = (el.getAttribute('name') || '').toLowerCase();
    const autocomplete = (el.getAttribute('autocomplete') || '').toLowerCase();
    const placeholder = (el.getAttribute('placeholder') || '').toLowerCase();
    const label = getLabel(el).toLowerCase();
    const all = `${type} ${name} ${autocomplete} ${placeholder} ${label}`;

    if (type === 'password' || autocomplete.includes('password')) return 'password';
    if (type === 'email' || autocomplete.includes('email') || name.includes('email')) return 'email';
    if (type === 'tel' || /phone|tel|手机|电话|mobile/.test(all)) return 'phone';
    if (/username|用户名|账号|account/.test(all) && type !== 'password') return 'username';
    if (type === 'url') return 'url';
    if (type === 'number' || (el.getAttribute('inputmode') || '').toLowerCase() === 'numeric') return 'number';
    if (['date', 'datetime-local', 'time', 'month', 'week'].includes(type)) return 'date';
    if (/code|验证码|captcha|otp/.test(all)) return 'code';
    if (/身份证|idcard|id.?number|identity/.test(all)) return 'id_number';
    if (autocomplete.includes('address') || /地址|address/.test(all)) return 'address';
    if (/name|姓名|昵称|名称|real.?name/.test(all) && !/username|用户名|账号/.test(all)) return 'name';
    return 'generic';
};

// 获取输入框校验元数据
const getInputMeta = (el) => {
    const tag = el.tagName.toLowerCase();
    if (tag !== 'input' && tag !== 'textarea' && tag !== 'select') return null;

    return {
        inputType: (el.getAttribute('type') || (tag === 'textarea' ? 'textarea' : tag === 'select' ? 'select' : 'text')).toLowerCase(),
        name: el.getAttribute('name') || '',
        autocomplete: el.getAttribute('autocomplete') || '',
        label: getLabel(el),
        required: el.required || el.getAttribute('aria-required') === 'true',
        maxlength: el.maxLength > 0 && el.maxLength < 524288 ? el.maxLength : null,
        minlength: el.minLength > 0 ? el.minLength : null,
        pattern: el.getAttribute('pattern') || null,
        min: el.getAttribute('min') || null,
        max: el.getAttribute('max') || null,
        step: el.getAttribute('step') || null,
        title: el.getAttribute('title') || '',
        inputMode: el.getAttribute('inputmode') || '',
        fieldCategory: getFieldCategory(el)
    };
};
```

**Step 2: 在 results.push 中添加 inputMeta 字段**

将 `results.push({...})` 中添加一行：

```javascript
results.push({
    tag: node.tagName.toLowerCase(),
    type: (node.getAttribute('type') || '').toLowerCase(),
    role: (node.getAttribute('role') || '').toLowerCase(),
    text: (node.textContent || '').trim().substring(0, 100),
    placeholder: node.getAttribute('placeholder') || '',
    ariaLabel: node.getAttribute('aria-label') || '',
    selector: genSelector(node),
    interactionType: getInteractionType(node),
    region: getRegion(node),
    position: {
        x: Math.round(rect.x),
        y: Math.round(rect.y),
        width: Math.round(rect.width),
        height: Math.round(rect.height)
    },
    disabled: node.disabled || node.getAttribute('aria-disabled') === 'true',
    visible: true,
    inputMeta: getInputMeta(node)  // 新增：仅 input/textarea/select 有值，其余为 null
});
```

**Step 3: 验证改动**

创建一个简单测试 HTML 文件，运行 discover 验证 inputMeta 输出：

```bash
# 创建测试页面
cat > /tmp/test-input-meta.html << 'HTMLEOF'
<!DOCTYPE html>
<html><body>
<form>
  <label for="username">用户名</label>
  <input id="username" name="username" type="text" required maxlength="20" minlength="3" placeholder="请输入用户名">

  <label for="email">邮箱</label>
  <input id="email" name="email" type="email" required placeholder="name@example.com">

  <label for="phone">手机号</label>
  <input id="phone" name="phone" type="tel" required pattern="^1[3-9]\d{9}$" maxlength="11" placeholder="请输入手机号">

  <label for="password">密码</label>
  <input id="password" name="password" type="password" required minlength="8" maxlength="32" autocomplete="new-password">

  <label for="age">年龄</label>
  <input id="age" name="age" type="number" min="1" max="150" step="1">

  <label for="code">验证码</label>
  <input id="code" name="code" type="text" maxlength="6" placeholder="请输入验证码">

  <label for="bio">简介</label>
  <textarea id="bio" name="bio" maxlength="200" placeholder="介绍一下自己"></textarea>

  <button type="submit">提交</button>
</form>
</body></html>
HTMLEOF

# 启动临时 HTTP 服务（后台）
cd /tmp && python3 -m http.server 18899 &
HTTP_PID=$!

# 运行 discover
SKILL_DIR="skills/demo-doc-generator"
$SKILL_DIR/.venv/bin/python3 $SKILL_DIR/capture/scripts/capture.py discover \
  --url http://localhost:18899/test-input-meta.html \
  --output /tmp/test-discovery.json

# 检查输出中的 inputMeta
python3 -c "
import json
with open('/tmp/test-discovery.json') as f:
    data = json.load(f)
for el in data['elements']:
    if el.get('inputMeta'):
        meta = el['inputMeta']
        print(f\"{meta['fieldCategory']:10s} | {meta['label']:10s} | required={meta['required']} | maxlength={meta['maxlength']} | pattern={meta['pattern']}\")
"

# 清理
kill $HTTP_PID
```

Expected output: 每个输入框都有正确的 `fieldCategory`（username, email, phone, password, number, code, generic）和对应的 HTML 属性值。

**Step 4: 提交**

```bash
git add skills/demo-doc-generator/capture/scripts/capture.py
git commit -m "feat: add inputMeta collection and fieldCategory classification to capture.py"
```

---

### Task 2: capture/SKILL.md — 文档更新

**Files:**
- Modify: `skills/demo-doc-generator/capture/SKILL.md`

**Step 1: 在阶段 B4 的 plan.json elements 示例中添加 inputMeta 字段**

在 `capture/SKILL.md` 第 90-101 行的 `elements` 示例中，为 input 类元素添加 `inputMeta` 示例：

```json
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
  ]
```

**Step 2: 在阶段 B2 的元素分组说明中补充 inputMeta 透传规则**

在 `capture/SKILL.md` 第 62-63 行（表单输入类）之后添加说明：

```markdown
   - 表单输入类（输入框/下拉/开关）→ 截聚焦态 + 错误态
     - **如果 discovery.json 中该元素有 `inputMeta` 字段，须原样透传到 plan.json 的对应 element 中**
```

**Step 3: 在 manifest.json 格式说明中添加 inputMeta 示例**

在 `capture/SKILL.md` 末尾的"输出产物"部分（第 166-181 行），`screenshots` 格式示例之后添加：

```markdown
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
```

**Step 4: 提交**

```bash
git add skills/demo-doc-generator/capture/SKILL.md
git commit -m "feat: document inputMeta transparency in capture SKILL.md"
```

---

### Task 3: product-spec/SKILL.md — 新增"表单校验规则"章节

**Files:**
- Modify: `skills/demo-doc-generator/product-spec/SKILL.md`

**Step 1: 在自适应裁剪规则表格中添加新章节**

在 `product-spec/SKILL.md` 第 43-54 行的裁剪规则表格中，在"三、功能说明"之后添加一行：

```markdown
| 三.五、表单校验规则 | manifest 中有 `inputMeta` 的元素 ≥ 1 | 跳过 |
```

**Step 2: 替换现有表单校验模板**

删除 `product-spec/SKILL.md` 第 111-123 行的旧表单校验模板：

```markdown
**表单校验规则（仅表单类功能需要）：**

#### 表单：{表单名称}

**表单字段：**

| 字段名 | 类型 | 必填 | 格式要求 | 长度限制 | 校验规则 | 校验失败提示 |
|--------|------|------|----------|----------|----------|-------------|

**提交校验：**
- 前端实时校验项（输入时/失焦时触发）
- 提交时整体校验项
```

替换为简短引用：

```markdown
**表单校验规则：** 详见"三.五、表单校验规则"章节。
```

**Step 3: 在"三、功能说明"和"四、业务流程"之间插入完整的表单校验规则章节**

在第 125 行（`### 四、业务流程` 之前）插入：

```markdown
### 三.五、表单校验规则

> 本章节仅在 manifest.json 中存在含 `inputMeta` 字段的元素时生成。

#### 字段汇总

| 字段名 | 所属区域 | 字段类型 | 必填 | 确定规则 | 推测规则 |
|--------|----------|----------|------|----------|----------|
| {label} | {region} | {fieldCategory} | {required} | {count} | {count} |

#### 通用校验（适用于所有输入框）

以下规则从 HTML 属性中直接提取，标注 ✅ 为确定规则：

| 校验维度 | 规则 | 触发时机 | 错误提醒 |
|----------|------|----------|----------|
| 必填检查 | required=true 的字段不可为空 | 提交时 / 失焦时 | "请输入{label}" ✅ |
| 类型校验 | 输入内容须符合字段类型（如邮箱格式、数字） | 输入时 / 失焦时 | "请输入正确的{label}" ✅ |
| 长度限制 | minlength ≤ 实际长度 ≤ maxlength | 输入时 | "{label}长度应在 {min}-{max} 个字符之间" ✅ |
| 字符限制 | 符合 pattern 正则表达式 | 失焦时 | "{title}" 或 "格式不正确" ✅ |

> 根据每个字段的 `inputMeta` 属性值填写具体数值。无对应属性的行不要生成。

#### 差异化校验（按字段类型）

> 只为 manifest 中实际存在的 `fieldCategory` 生成对应小节。不存在的类型不要输出。

**以下每个小节的格式为：**

##### {类型中文名}（fieldCategory: {category}）

适用字段：{列出 manifest 中属于该类型的所有字段 label}

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| ... | ... | ✅ 或 ⚠️ 推测 |

**各类型的校验维度参考：**

**名称类（name / username）：**
- 重名检查：提交时校验是否已存在同名记录 → ⚠️ 推测
- 字符范围：仅允许中文/字母/数字/下划线 → ⚠️ 推测（若有 pattern 属性则 ✅）
- 敏感词过滤：禁止包含违规词汇 → ⚠️ 推测
- 首尾空格：自动 trim，不允许纯空格 → ⚠️ 推测

**手机号类（phone）：**
- 格式校验：11 位纯数字 → ⚠️ 推测（若有 pattern 则 ✅）
- 号段校验：1[3-9] 开头的有效号段 → ⚠️ 推测
- 国际号码：如页面有区号选择器，需校验区号+号码组合 → ⚠️ 推测
- 唯一性：提交时校验是否已绑定 → ⚠️ 推测

**密码类（password）：**
- 强度要求：大小写 + 数字 + 特殊字符组合 → ⚠️ 推测（若有 pattern/minlength 则 ✅）
- 确认密码：与"确认密码"字段值一致 → ⚠️ 推测
- 原密码校验：修改密码场景，新密码不可与原密码相同 → ⚠️ 推测
- 密码可见切换：密码显示/隐藏切换按钮 → ⚠️ 推测

**邮箱类（email）：**
- 格式校验：符合标准邮箱格式（xxx@xxx.xxx） → ✅（type=email）
- 域名校验：@ 后域名格式有效 → ⚠️ 推测
- 唯一性：提交时校验是否已注册 → ⚠️ 推测

**验证码类（code）：**
- 位数限制：4-6 位纯数字 → ⚠️ 推测（若有 maxlength 则 ✅）
- 有效期：超时需重新获取 → ⚠️ 推测
- 发送频率：60s 内不可重复获取 → ⚠️ 推测

**身份证类（id_number）：**
- 格式校验：18 位，末位可为 X → ⚠️ 推测
- 校验位验证：最后一位校验码计算 → ⚠️ 推测
- 年龄范围：出生日期在合理范围内 → ⚠️ 推测

**数字类（number）：**
- 范围限制：min ≤ 值 ≤ max → ✅（若有 min/max）或 ⚠️ 推测
- 步长：值为 step 的整数倍 → ✅（若有 step）或 ⚠️ 推测
- 精度：小数位数限制 → ⚠️ 推测

**URL 类（url）：**
- 格式校验：必须包含协议头 http(s):// → ✅（type=url）
- 可达性：提交时校验 URL 是否可访问 → ⚠️ 推测

**地址类（address）：**
- 层级完整：省/市/区需完整选择 → ⚠️ 推测
- 详细地址：需具体到门牌号 → ⚠️ 推测

**日期类（date）：**
- 范围限制：min ≤ 日期 ≤ max → ✅（若有 min/max）或 ⚠️ 推测
- 格式要求：符合日期格式 → ✅（type=date）

**通用文本类（generic）：**
- XSS 防护：过滤 HTML/script 标签 → ⚠️ 推测
- 长度提示：接近 maxlength 时显示剩余字数 → ⚠️ 推测

> ⚠️ 标注"推测"的规则为基于字段类型的合理推测，具体实现以开发为准。
```

**Step 4: 提交**

```bash
git add skills/demo-doc-generator/product-spec/SKILL.md
git commit -m "feat: add form validation rules chapter to product-spec SKILL.md"
```

---

### Task 4: user-guide/SKILL.md — 填写提示 + 校验 FAQ

**Files:**
- Modify: `skills/demo-doc-generator/user-guide/SKILL.md`

**Step 1: 在操作指南格式中添加输入框填写提示**

在 `user-guide/SKILL.md` 第 71-84 行的任务格式示例之后，添加输入框步骤的增强格式：

```markdown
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
```

**Step 2: 在 FAQ 章节添加校验相关条目规则**

在 `user-guide/SKILL.md` 第 110-115 行（常见问题方向列表）中追加：

```markdown
**基于 inputMeta 的校验相关 FAQ（仅在 manifest 中存在对应 fieldCategory 时生成）：**
- 存在 `required=true` 的字段 → Q: 提交时提示"请填写 XX"怎么办？
- 存在 `fieldCategory=password` → Q: 密码要求是什么？/ 密码不够安全怎么办？
- 存在 `fieldCategory=phone` → Q: 手机号格式不对怎么办？
- 存在 `fieldCategory=email` → Q: 邮箱收不到验证邮件怎么办？
- 存在 `fieldCategory=code` → Q: 验证码过期了怎么办？/ 收不到验证码？
- 存在 `fieldCategory=name` 或 `username` → Q: 提示名称已存在怎么办？

> 校验类 FAQ 与其他 FAQ 统一排序，总数仍控制在 3-5 条。不要因为有 inputMeta 就超额生成。
```

**Step 3: 提交**

```bash
git add skills/demo-doc-generator/user-guide/SKILL.md
git commit -m "feat: add input fill-in tips and validation FAQ to user-guide SKILL.md"
```

---

### Task 5: 端到端验证

**Files:**
- 无新文件，验证已有改动

**Step 1: 验证 capture.py discover 输出**

使用 Task 1 Step 3 中的测试 HTML 运行 discover，确认：
- 每个 input/textarea/select 元素都有 `inputMeta` 字段
- `fieldCategory` 分类正确（username, email, phone, password, number, code, generic）
- `required`, `maxlength`, `minlength`, `pattern`, `min`, `max` 等属性值正确
- 非输入元素（button 等）的 `inputMeta` 为 `null`

**Step 2: 检查所有 SKILL.md 文件语法**

```bash
# 确认所有 SKILL.md 文件的 frontmatter 格式正确
for f in skills/demo-doc-generator/capture/SKILL.md \
         skills/demo-doc-generator/product-spec/SKILL.md \
         skills/demo-doc-generator/user-guide/SKILL.md; do
    echo "=== $f ==="
    head -5 "$f"
    echo "---"
done
```

**Step 3: 确认 git 状态干净**

```bash
git status
git log --oneline -5
```

Expected: 4 个新提交，无未提交的改动。
