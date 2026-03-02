# demo-doc-generator 输入框校验规则增强 — 设计文档

> 日期：2026-03-02
> 状态：已确认

## 一、概述

为 demo-doc-generator 增加输入框校验规则生成能力。在 capture 阶段采集 HTML 校验属性并自动分类字段类型，在文档生成阶段（product-spec / user-guide）基于采集数据生成通用校验 + 差异化校验规则。

**核心原则：**
- HTML 属性 → 确定规则（✅）
- Claude 推断 → 推测规则（⚠️ 推测）
- 只为 manifest 中实际存在的字段类型生成对应校验章节

## 二、capture.py 增强

### 2.1 discover_elements() 新增采集字段

对 `interactionType === 'input'` 或 `tag === 'select'` 的元素，额外采集 `inputMeta` 对象：

```json
{
  "inputMeta": {
    "inputType": "text|password|email|tel|number|url|date|search|...",
    "name": "username",
    "autocomplete": "username|email|tel|new-password|current-password|...",
    "label": "用户名",
    "required": true,
    "maxlength": 20,
    "minlength": 6,
    "pattern": "^[a-zA-Z0-9]+$",
    "min": null,
    "max": null,
    "step": null,
    "title": "请输入6-20位字母数字",
    "inputMode": "numeric",
    "fieldCategory": "username"
  }
}
```

**label 获取逻辑：**
1. `<label for="id">` 关联的文本
2. 父级 `<label>` 包裹的文本
3. `aria-label` 属性
4. `placeholder` 兜底

### 2.2 字段自动分类规则

基于 `type`、`name`、`autocomplete`、`placeholder`、`label` 综合判断，优先级从上到下：

| fieldCategory | 匹配规则 |
|---|---|
| `password` | type=password, 或 autocomplete 含 password |
| `email` | type=email, 或 name/autocomplete 含 email |
| `phone` | type=tel, 或 name/placeholder 含 phone/tel/手机/电话 |
| `username` | name/autocomplete 含 username, 或 label/placeholder 含 "用户名/账号" |
| `name` | name/label 含 name/姓名/昵称/名称（排除已匹配 username） |
| `url` | type=url |
| `number` | type=number, 或 inputMode=numeric |
| `date` | type=date/datetime-local/time |
| `code` | name/placeholder 含 code/验证码/captcha |
| `address` | autocomplete 含 address, 或 label 含 地址 |
| `id_number` | name/placeholder 含 身份证/idcard |
| `generic` | 以上均不匹配 |

### 2.3 输出变化

`discovery.json` 中 `interactionType === 'input'` 的元素多一个 `inputMeta` 字段。其他元素不受影响。

## 三、product-spec SKILL.md — 新增"表单校验规则"章节

### 3.1 章节位置与包含条件

| 章节 | 包含条件 | 无数据时处理 |
|---|---|---|
| 三.X 表单校验规则 | manifest 中有 inputMeta 的元素 ≥ 1 | 跳过 |

位于"三、功能说明"之后。

### 3.2 章节结构

#### 通用校验（适用于所有输入框）

| 校验维度 | 规则 | 触发时机 | 错误提醒 |
|----------|------|----------|----------|
| 必填检查 | required=true 的字段不可为空 | 提交时 / 失焦时 | "请输入{label}" |
| 类型校验 | 输入内容须符合字段类型 | 输入时 / 失焦时 | "请输入正确的{label}" |
| 长度限制 | minlength ≤ 实际长度 ≤ maxlength | 输入时 | "长度应在 X-Y 之间" |
| 字符限制 | 符合 pattern 正则 | 失焦时 | "{title}" 或 "格式不正确" |

通用校验规则从 HTML 属性中提取，标注 ✅ 为确定规则。

#### 差异化校验（按字段类型）

只为 manifest 中存在的 fieldCategory 生成对应小节。

**名称类（name / username）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 重名检查 | 提交时校验是否已存在同名记录 | ⚠️ 推测 |
| 字符范围 | 仅允许中文/字母/数字/下划线 | ⚠️ 推测（或从 pattern ✅） |
| 敏感词过滤 | 禁止包含违规词汇 | ⚠️ 推测 |
| 首尾空格 | 自动 trim，不允许纯空格 | ⚠️ 推测 |

**手机号类（phone）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 格式校验 | 11 位纯数字 | ⚠️ 推测（或从 pattern ✅） |
| 号段校验 | 1[3-9] 开头的有效号段 | ⚠️ 推测 |
| 国际号码 | 如有区号选择器，需校验区号+号码组合 | ⚠️ 推测 |
| 唯一性 | 提交时校验是否已绑定 | ⚠️ 推测 |

**密码类（password）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 强度要求 | 大小写 + 数字 + 特殊字符 | ⚠️ 推测（或从 pattern/minlength ✅） |
| 确认密码 | 与"确认密码"字段一致 | ⚠️ 推测 |
| 原密码校验 | 修改密码时，新密码不可与原密码相同 | ⚠️ 推测 |
| 可见切换 | 密码显示/隐藏按钮 | ⚠️ 推测 |

**邮箱类（email）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 格式校验 | 符合 RFC 5322 邮箱格式 | ✅ type=email |
| 域名校验 | 校验 @ 后域名是否有效 | ⚠️ 推测 |
| 唯一性 | 提交时校验是否已注册 | ⚠️ 推测 |

**验证码类（code）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 位数限制 | 4-6 位纯数字 | ⚠️ 推测（或从 maxlength ✅） |
| 有效期 | 超时需重新获取 | ⚠️ 推测 |
| 发送频率 | 60s 内不可重复获取 | ⚠️ 推测 |

**身份证类（id_number）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 格式校验 | 18 位，末位可为 X | ⚠️ 推测 |
| 校验位 | 最后一位校验码验证 | ⚠️ 推测 |
| 年龄范围 | 出生日期在合理范围内 | ⚠️ 推测 |

**数字类（number）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 范围限制 | min ≤ 值 ≤ max | ✅ 或 ⚠️ 推测 |
| 步长 | 值为 step 的整数倍 | ✅ 或 ⚠️ 推测 |
| 精度 | 小数位数限制 | ⚠️ 推测 |

**URL 类（url）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 格式校验 | 必须包含协议头 http(s):// | ✅ type=url |
| 可达性 | 提交时校验 URL 是否可访问 | ⚠️ 推测 |

**地址类（address）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| 层级完整 | 省/市/区需完整选择 | ⚠️ 推测 |
| 详细地址 | 不可仅填写省市，需具体到门牌号 | ⚠️ 推测 |

**通用文本类（generic）**

| 校验维度 | 规则 | 来源 |
|----------|------|------|
| XSS 防护 | 过滤 HTML/script 标签 | ⚠️ 推测 |
| 长度提示 | 接近 maxlength 时显示剩余字数 | ⚠️ 推测 |

### 3.3 生成规则

1. 只为 manifest 中存在的 fieldCategory 生成对应小节
2. 每个字段生成一行汇总表：字段名、所属区域、类型、确定规则数、推测规则数
3. HTML 属性直接读取的标 ✅，Claude 推断的标 ⚠️ 推测
4. 推测规则前统一加："⚠️ 以下为推测性内容，具体实现以开发为准"

## 四、user-guide SKILL.md — 填写引导 + 错误 FAQ

### 4.1 操作步骤中嵌入填写提示

在 Step 格式中，遇到输入框操作时追加提示块：

```markdown
**Step 2:** 填写手机号

![Step 2](./screenshots/flows/xxx/step-02-fill-phone.png)

> 💡 请输入 11 位手机号码，以 1 开头。系统会自动检测号码是否已注册。
```

**提示生成规则：**
- `required=true` → "此项为必填"
- `maxlength` 存在 → "最多输入 X 个字符"
- `fieldCategory=phone` → "请输入 11 位手机号码"
- `fieldCategory=password` → "建议包含大小写字母和数字"
- `fieldCategory=email` → "请输入有效的邮箱地址，如 name@example.com"
- 只挑与用户操作最相关的 1-2 条，不堆砌

### 4.2 FAQ 新增校验相关条目

基于 `inputMeta` 自动补充：

| 触发条件 | 生成的 FAQ |
|---|---|
| 存在 required 字段 | Q: 提交时提示"请填写 XX"怎么办？ |
| 存在 password 类型 | Q: 密码要求是什么？ |
| 存在 phone 类型 | Q: 手机号格式不对怎么办？ |
| 存在 email 类型 | Q: 邮箱收不到验证邮件？ |
| 存在 code 类型 | Q: 验证码过期了怎么办？ |
| 存在 name/username 且推测重名 | Q: 提示名称已存在怎么办？ |

**约束：**
- 仅从截图和 inputMeta 中有证据时才生成
- FAQ 总数仍控制在 3-5 条，校验相关与其他 FAQ 统一排序
- 口语化，不出现技术术语

### 4.3 不改动的部分

- "快速开始"、"功能导航"章节不变
- 不新增独立的"校验规则"章节
- 只在操作上下文中自然嵌入提示

## 五、数据流转

```
capture.py discover
    ↓ discovery.json（元素增加 inputMeta 字段）

Claude 分析 discovery.json → 生成 plan.json
    ↓ plan.json（elements 中 input 类元素携带 inputMeta）

capture.py capture
    ↓ manifest.json（entries 中 input 类元素透传 inputMeta）

product-spec 读取 manifest.json
    ↓ 有 inputMeta 的 entry → 生成"表单校验规则"章节

user-guide 读取 manifest.json
    ↓ 有 inputMeta 的 entry → 步骤中嵌入填写提示 + FAQ 补充
```

### 5.1 各环节职责边界

| 环节 | 做什么 | 不做什么 |
|---|---|---|
| capture.py discover | 采集 HTML 属性 + 字段分类 | 不推断业务规则 |
| Claude 生成 plan.json | 透传 inputMeta 到 plan | 不修改 inputMeta 内容 |
| capture.py capture | 透传 inputMeta 到 manifest | 不修改 inputMeta 内容 |
| product-spec | 从 inputMeta 提取确定规则 + 推断差异化规则 | 不编造没有证据的规则 |
| user-guide | 从 inputMeta 提取用户可感知的提示 | 不暴露技术细节 |

## 六、改动文件清单

| 文件 | 改动类型 | 内容 |
|---|---|---|
| `capture/scripts/capture.py` | 修改 | `discover_elements()` 增加 inputMeta 采集 + fieldCategory 分类 |
| `capture/SKILL.md` | 修改 | 阶段 B 说明 plan.json 中 elements 透传 inputMeta |
| `product-spec/SKILL.md` | 修改 | 新增"表单校验规则"章节模板 + 生成规则 |
| `user-guide/SKILL.md` | 修改 | Step 格式增加填写提示 + FAQ 补充条件 |

**不改动：**
- `skill.json`（所有层级）
- 主入口 `SKILL.md`
- `setup.sh`
- `requirements.txt`
