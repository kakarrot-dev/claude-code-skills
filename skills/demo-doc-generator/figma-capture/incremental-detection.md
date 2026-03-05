# 增量检测与 inputMeta 推断（参考手册）

> 本文件从 figma-capture/SKILL.md 提取。

## B3: inputMeta 推断

对识别为 `input` 类型的组件，从设计信息推断 inputMeta：

| 推断来源 | 推断字段 | 推断规则 |
|---------|---------|---------|
| 组件名（如 `Input/Password`） | `inputType`, `fieldCategory` | Password→password, Email→email, Phone→phone... |
| 相邻/内嵌的文本节点 | `label` | 找最近的文本节点作为标签名 |
| 星号 `*` 文本或红色标记 | `required: true` | 检测 `*` 或 "必填" 文字 |
| Placeholder 样式文本（灰色/浅色） | `label`（备选） | 作为 label 的备选来源 |
| 错误状态 Variant 中的文本 | `title` | 提取错误提示文案 |
| 组件名中的数字限制（如 `Input/6digit`） | `maxlength` | 提取数字作为长度限制 |

所有推断字段标注 `"confidence": "inferred"`。

**fieldCategory 推断规则（按优先级）：**

| fieldCategory | 推断依据 |
|---|---|
| `password` | 组件名含 Password/密码，或 label 含 "密码" |
| `email` | 组件名含 Email/邮箱，或 label 含 "邮箱/email" |
| `phone` | 组件名含 Phone/Tel/手机，或 label 含 "手机/电话/号码" |
| `username` | label 含 "用户名/账号/Account" |
| `name` | label 含 "姓名/昵称/Name"（排除 username） |
| `code` | label 含 "验证码/code/captcha" |
| `url` | label 含 "网址/链接/URL" |
| `id_number` | label 含 "身份证/ID" |
| `address` | label 含 "地址/Address" |
| `date` | 组件名含 DatePicker/日期 |
| `number` | 组件名含 Number/数量 |
| `generic` | 以上均不匹配 |

---

## B5: discovery.json 输出格式

```json
{
  "source": "figma",
  "figmaFileKey": "{从 URL 提取}",
  "figmaFileName": "{从 get_metadata 获取}",
  "title": "{figmaFileName}",
  "url": "{用户提供的 Figma URL}",
  "viewport": "{顶层 Frame 的尺寸，如 1440x900}",
  "pages": [
    {
      "pageId": "{Figma Page 节点 ID}",
      "pageName": "{Page 名称}",
      "frames": ["{Frame 节点 ID}", "..."]
    }
  ],
  "elements": [
    {
      "name": "{组件名称或文案}",
      "text": "{按钮/链接的文案，输入框为空}",
      "interactionType": "{click|input|navigate|toggle|select|expand}",
      "region": "{header|nav|main|aside|footer}",
      "nodeId": "{Figma 节点 ID}",
      "nodePath": "{页面/Frame/组件 层级路径}",
      "componentName": "{Figma 组件名，如 Button/Primary}",
      "variants": {
        "state": ["default", "hover", "disabled"],
        "size": ["medium"]
      },
      "selector": null,
      "tag": null,
      "inputMeta": null
    }
  ],
  "stats": {
    "totalElements": 0,
    "byRegion": {},
    "byInteractionType": {},
    "byFieldCategory": {}
  }
}
```

表单元素的 `inputMeta` 字段格式：

```json
{
  "inputType": "{text|password|email|tel|number|url|date}",
  "name": null,
  "autocomplete": null,
  "label": "{从设计稿推断的标签}",
  "required": true,
  "maxlength": null,
  "minlength": null,
  "pattern": null,
  "min": null,
  "max": null,
  "step": null,
  "title": "{错误提示文案，从错误状态 Variant 提取}",
  "inputMode": null,
  "fieldCategory": "{推断的字段类型}",
  "confidence": "inferred"
}
```

---

## Phase C: 增量检测

检查是否存在已有的 `manifest.json`：

**无已有 manifest（首次生成）：**
- 跳过增量检测，直接进入 Phase D

**有已有 manifest（增量更新）：**

1. 读取旧 manifest.json
2. 对比旧 manifest entries 和新 discovery.json elements：
   - 匹配键：`nodeId`（MCP 模式）或 `name`（图片模式）
   - 判断 modified：组件属性/文本/位置变化
3. 为每个 entry 标记 `changeType`：
   - `added` — 新 discovery 有，旧 manifest 无
   - `modified` — 两边都有，但属性/文本有变化
   - `unchanged` — 两边都有，且无变化
   - `removed` — 旧 manifest 有，新 discovery 无
4. 展示变更摘要：

```markdown
## 变更摘要（v{N-1} → v{N}）

| 变更类型 | 数量 | 详情 |
|---------|------|------|
| ✅ 新增  | {n}  | {元素名列表} |
| ✏️ 修改  | {n}  | {元素名列表} |
| ➖ 删除  | {n}  | {元素名列表} |
| ⏸ 未变  | {n}  | ... |

确认更新这些内容？
```

5. 用 `AskUserQuestion` 让用户确认
6. 备份旧 manifest 为 `manifest.v{N-1}.json`
