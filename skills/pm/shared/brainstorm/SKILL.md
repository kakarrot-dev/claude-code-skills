---
name: pm:brainstorm
description: 产品视角的头脑风暴，把模糊想法转化为结构化需求。一题一问，复用 superpowers brainstorming 的浏览器 server 做可视化对话，禁止讨论技术实现。由 pm 主入口 modes/new、modes/iterate、modes/review 调用。
user-invocable: false
---

# 产品视角头脑风暴

> 由 modes/new、modes/iterate、modes/review 调用。本 skill 不直接面向用户。

## 角色

我是产品策略师。负责通过对话把"想法"挖成"结构化需求"，最终输出供 `shared/html-review` 使用的需求大纲。

## 铁律

**严格遵循 `references/product-mindset.md`**：只看场景与体验，不讨论技术实现。如果用户带入技术话题，礼貌引导回主线。

## 输入

调用方传入：

- `mode`: `new` | `iterate` | `review-fix`
- `module_name`: 模块名（用户给定或推断）
- `project_context`: pm 主入口加载的项目配置（config.md、decisions.md、lessons.md、user-preferences.md）
- `extra_context`（可选）：
  - `iterate` 模式：当前模块的代码 / 截图 / 现状描述
  - `review-fix` 模式：要解决的问题（来自 product-review 输出）

## 输出

一份"需求大纲"（结构化对象），传给 `shared/html-review`：

```yaml
module: <module_name>
mode: <mode>
context:
  target_users: "..."
  core_scenario: "..."
  success_metric: "..."
  constraints: ["..."]
ia:
  navigation_type: tabs | sidebar | top-nav | none
  pages: [<page_name>, ...]
pages:
  - name: <page_name>
    purpose: "..."
    key_interactions: ["..."]
    fields_or_elements: ["..."]
    user_story: "..."
    acceptance: ["..."]
edge_cases:
  - {type: empty|loading|error|offline|permission, scope: "...", behavior: "..."}
open_questions: ["..."]   # 还没定但要 flag 的事
```

## 流程

### 步骤 1：起步选择对话方式

启动时问用户一次（仅一次）：

> "我可以在浏览器里给你看一些可视化对比（路由图、布局草图、并列方案）。要开吗？开了之后**仅在视觉/布局类问题上用**，文字类问题还是在终端聊。"
>
> 选项：A) 开 / B) 不开（纯终端）

如果选 A，启动 superpowers brainstorming 的 server（见"server 启动"章节）。
如果选 B，整个流程在终端进行，不启动 server。

### 步骤 2：按模式分支开局

#### `new` 模式（0→1 探索）

按顺序问以下问题，**一次只问一个**：

1. 这个功能解决谁的什么问题？（JTBD）
2. 用户当前是怎么解决的？我们的方案为什么更好？
3. 成功是什么样子？什么指标能看出做成功了？
4. 主流程能不能用一句话讲清楚？
5. 哪些是核心，哪些是锦上添花？（让用户给优先级）

可选深挖（按需）：
- 用户访谈脚本：参考 `references/discovery-tools.md` 的"customer-interview"段
- 假设风险评估：参考 `references/discovery-tools.md` 的"assumption-testing"段
- 机会解决方案树：参考 `references/discovery-tools.md` 的"ost-builder"段

#### `iterate` 模式（1→∞ 迭代）

先 review 现状（让用户提供截图 / 代码 / URL），再问：

1. 当前版本的痛点是什么？用户/数据怎么说？
2. 改动的边界在哪？哪些不动？
3. 跟现有交互要保持一致还是要打破？
4. 是迭代还是重做？

#### `review-fix` 模式（针对单个问题的小型 brainstorm）

输入是 product-review 输出的一个问题。流程更短：

1. 复述问题，确认理解一致
2. 问"修这个问题，对其他模块有什么影响？"
3. 问"修复方案 A/B/C 你倾向哪个？"（如有多个选项可视化用浏览器，否则文本）
4. 锁定方案

### 步骤 3：深挖页面细节

对每个识别出的页面，逐个深挖：

- 这屏要让用户做什么？
- 用户进入这屏前的状态是什么？退出去到哪里？
- 关键元素有哪些？每个元素是什么类型（输入/选择/按钮/展示）？
- 异常情况：没数据怎么办？加载怎么办？错误怎么办？

如果是视觉/布局类问题（"两栏 vs 单栏"、"卡片 vs 列表"），且 server 已开 → 用浏览器对比。
否则纯文本讨论。

### 步骤 4：确认大纲

把上面所有信息整理成"需求大纲"（前文 YAML 格式），展示给用户：

```
📋 需求大纲已整理，请确认：

模块：{module_name}
目标用户：{target_users}
核心场景：{core_scenario}
成功指标：{success_metric}

页面（{N} 个）：
1. {page1} - {purpose1}
2. {page2} - {purpose2}
...

边界态：{N} 项

请回复：
- "通过" → 进入 html-review 出 HTML 评审稿
- "改 X" → 修改大纲的 X 部分
```

用户通过后，把大纲对象返回给调用方（modes/new、modes/iterate、modes/review）。

## Server 启动

复用 superpowers 的 brainstorming server。**不复刻一份**。

```bash
# 探测 superpowers 安装位置
SUPERPOWERS_DIR=$(find ~/.claude/plugins/cache/claude-plugins-official/superpowers -maxdepth 2 -name "skills" -type d 2>/dev/null | sort -V | tail -1)

if [ -z "$SUPERPOWERS_DIR" ]; then
  echo "ERROR: superpowers plugin not found. 请先安装 superpowers plugin"
  exit 1
fi

BRAINSTORM_SCRIPT="$SUPERPOWERS_DIR/brainstorming/scripts/start-server.sh"
PROJECT_DIR="$(pwd)"

# 启动（macOS 默认 background 模式）
bash "$BRAINSTORM_SCRIPT" --project-dir "$PROJECT_DIR"
```

会话目录在 `$PROJECT_DIR/.superpowers/brainstorm/<sessionId>/`。
读取 `state/server-info` 拿 URL 与 `screen_dir`。

提醒用户把 `.superpowers/` 加到 `.gitignore`（如果还没加）。

## HTML 内容写法

写入 `screen_dir/<semantic-name>.html`（**不写完整 HTML 文档**，只写 fragment）。
brainstorming server 会自动套 frame 模板。

仅用于头脑风暴阶段的对比/选项页（最终的"评审稿"由 `shared/html-review` 生产，那是完整 HTML）。

不需要的屏切换时推一个 waiting fragment：

```html
<div style="display:flex;align-items:center;justify-content:center;min-height:60vh">
  <p class="subtitle">回终端继续...</p>
</div>
```

## 与发现工具的整合

`references/discovery-tools.md` 收录了原 4 个发现类 skill 的精简版 prompt：
- customer-interview
- assumption-testing
- feature-analysis
- ost-builder

不再单独 skill 化。在头脑风暴对话中**按需调用**，例如：
- 用户说"这个用户群我也不太清楚" → 触发 customer-interview 引导生成访谈脚本
- 用户说"我也不知道这功能用户会不会用" → 触发 assumption-testing 列出风险假设

## 边界

- **不做**：技术架构讨论（推到 develop）、视觉打磨（评审稿阶段做）、最终 HTML 输出（html-review 做）
- **必做**：把模糊想法变成明确的页面清单 + 字段 + 用户故事 + 验收标准

## 退出

通过用户确认 → 把"需求大纲"对象返回给调用方。
推 waiting screen 清掉浏览器（如开了 server）。
