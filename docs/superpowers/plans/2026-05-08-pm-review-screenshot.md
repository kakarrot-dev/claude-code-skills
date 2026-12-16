# pm:review 截图能力 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 给 `pm:review` 模式增加截图能力（含双清单模式：快速 / 完整），让审查报告做到「图 + 一句话 = 一条可指派任务」。

**Architecture:** 新建 `skills/pm/shared/screenshot/` 子 skill 封装 macOS `screencapture` 命令；改造 `modes/review/SKILL.md` 加入截图工作流与清单模式选择；`html-review` 模板加 `<figure>/<figcaption>` 渲染与 JSON Schema 字段。

**Tech Stack:** Bash 4+、macOS `screencapture`、Markdown、HTML/CSS

**Spec:** `docs/plans/2026-05-08-pm-review-screenshot-design.md`

---

## File Structure

| 文件 | 类型 | 责任 |
|---|---|---|
| `skills/pm/shared/screenshot/SKILL.md` | 新建 | 子 skill 入口，描述触发与使用规范 |
| `skills/pm/shared/screenshot/capture.sh` | 新建 | macOS 截图封装，输出 markdown/HTML 引用 |
| `skills/pm/modes/review/SKILL.md` | 修改 | 加截图工作流 + 清单模式选择 + 双模板 |
| `skills/pm/references/html-review-template.md` | 修改 | 加 `.screenshot-figure` CSS + JSON Schema 字段 |
| `skills/pm/shared/html-review/SKILL.md` | 修改 | 描述 review 模式 figure 渲染 + 裸 img 检查 |
| `skills/pm/SKILL.md` | 修改 | 文档落库表加 assets/ |
| `README.md` | 视情况 | pm 模块描述如未变可不动 |

---

## Task 1: 创建 shared/screenshot 子 skill 与脚本

**Files:**
- Create: `skills/pm/shared/screenshot/SKILL.md`
- Create: `skills/pm/shared/screenshot/capture.sh`

- [ ] **Step 1: 创建 SKILL.md**

写入 `skills/pm/shared/screenshot/SKILL.md`（外层 4-backtick 包内含 3-backtick 的内容）：

````markdown
---
name: pm:screenshot
description: macOS 桌面应用与浏览器窗口截图工具。封装 screencapture 命令，支持交互式选窗与延时截图（捕获 hover/下拉/弹窗等交互态），自动落库到项目 docs/pm/assets/，输出可直接复制的 markdown 与 HTML 引用语句。由 pm:review 调用。
user-invocable: false
---

# 截图工具（screenshot）

> 由 `modes/review` 调用。本 skill 不直接面向用户。

## 角色

我封装 macOS 系统命令 `screencapture`，为 review 流程提供一行命令完成「截窗 → 落库 → 输出引用语句」的能力。

## 触发

review 模式审查员发现 UI / 交互 / 边界态问题，需要把现场截图加入审查报告或 HTML 评审稿时。

## 输入

通过 capture.sh 命令行参数：

- `<module-slug>`：模块名 kebab-case，如 `strategy-list`
- `--delay <秒>`：可选，延时 N 秒后自动截图（用于捕获交互态）
- `--seq <序号>`：可选，强制指定序号；不填自动取目录下下一个数字

## 输出

- 截图文件：`<项目根>/docs/pm/assets/YYYY-MM-DD-<slug>/NN.png`
- 终端打印：相对路径 + 两套引用语句（审查报告 markdown / HTML 评审稿）

## 使用示例

```bash
# 普通交互式选窗（鼠标变十字，空格切窗口模式）
bash skills/pm/shared/screenshot/capture.sh strategy-list

# 延时 5 秒截窗，期间审查员手动 hover / 展开下拉 / 弹窗
bash skills/pm/shared/screenshot/capture.sh strategy-list --delay 5

# 强制指定序号
bash skills/pm/shared/screenshot/capture.sh strategy-list --seq 3
```

## 配文规范（强制）

每张截图必须配一行 caption：

```
{对象} {问题或修复动作}
```

- 总长度 ≤ 25 字
- 不带 `@负责人`（任务指派走 git/Linear/PR）
- 范例：
  - `策略列表 状态标签错位`
  - `菜单项 hover 加 bg-soft 高亮`
  - `空状态缺 illustration + 文案`

## 平台限制

- **首期仅 macOS**。`uname` 检查非 Darwin 直接退出码 2
- Win / Linux 留扩展位（`capture.ps1` 等）

## 隐私提醒

截图前关闭含 token / 真实账号 / 用户敏感信息的窗口或脱敏。本 skill 不做自动脱敏。

## 退出

把截图相对路径与引用语句返回给调用方。
````

- [ ] **Step 2: 创建 capture.sh**

写入 `skills/pm/shared/screenshot/capture.sh`：

```bash
#!/bin/bash
# capture.sh - macOS 截图封装
# 用法：capture.sh <module-slug> [--delay <秒>] [--seq <序号>]

set -e

# 平台检查
if [[ "$(uname)" != "Darwin" ]]; then
  echo "❌ 当前仅支持 macOS。Win 端请等后续扩展（capture.ps1）"
  exit 2
fi

if [ -z "$1" ]; then
  echo "用法：capture.sh <module-slug> [--delay <秒>] [--seq <序号>]"
  exit 1
fi

MODULE="$1"
shift
DELAY=""
SEQ_ARG=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --delay) DELAY="$2"; shift 2 ;;
    --seq)   SEQ_ARG="$2"; shift 2 ;;
    *) echo "未知参数：$1"; exit 1 ;;
  esac
done

PROJECT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
DATE=$(date +%Y-%m-%d)
SLUG="$DATE-$MODULE"
DIR="$PROJECT_ROOT/docs/pm/assets/$SLUG"
mkdir -p "$DIR"

# 自动序号
if [ -z "$SEQ_ARG" ]; then
  NEXT=$(find "$DIR" -maxdepth 1 -name '*.png' | wc -l | tr -d ' ')
  SEQ=$(printf "%02d" $((NEXT + 1)))
else
  SEQ=$(printf "%02d" "$SEQ_ARG")
fi

OUT="$DIR/$SEQ.png"

# 截图
if [ -n "$DELAY" ]; then
  echo "⏱  ${DELAY}s 后自动截窗口，请尽快触发交互状态（hover / 展开菜单 / 弹窗等）"
  screencapture -T "$DELAY" -W "$OUT"
else
  screencapture -i -W "$OUT"
fi

if [ ! -f "$OUT" ]; then
  echo "❌ 截图取消或失败"
  exit 1
fi

REL_FROM_ROOT="docs/pm/assets/$SLUG/$SEQ.png"

echo "✅ 已保存：$REL_FROM_ROOT"
echo ""
echo "审查报告（docs/superpowers/reviews/*.md）引用："
echo "![](../../pm/assets/$SLUG/$SEQ.png)"
echo "_{对象} {问题或修复动作}_"
echo ""
echo "HTML 评审稿（docs/pm/*.html）引用："
echo "<figure class=\"screenshot-figure\">"
echo "  <img src=\"assets/$SLUG/$SEQ.png\" alt=\"\" class=\"screenshot\" />"
echo "  <figcaption>{对象} {问题或修复动作}</figcaption>"
echo "</figure>"
```

- [ ] **Step 3: 加可执行权限**

```bash
chmod +x skills/pm/shared/screenshot/capture.sh
```

- [ ] **Step 4: bash 语法检查**

```bash
bash -n skills/pm/shared/screenshot/capture.sh
```
预期：无输出（语法正确）。

- [ ] **Step 5: 验证缺参提示**

```bash
bash skills/pm/shared/screenshot/capture.sh
```
预期：打印用法 + 退出码 1。

- [ ] **Step 6: 验证未知参数提示**

```bash
bash skills/pm/shared/screenshot/capture.sh test-skill --bad-flag x
```
预期：`未知参数：--bad-flag` + 退出码 1。

- [ ] **Step 7: Commit**

```bash
git add skills/pm/shared/screenshot/SKILL.md skills/pm/shared/screenshot/capture.sh
git commit -m "$(cat <<'EOF'
feat(pm): 新增 shared/screenshot 子 skill

- 封装 macOS screencapture 命令
- 支持 --delay 延时截图（捕获 hover/下拉/弹窗交互态）
- 自动落库 docs/pm/assets/YYYY-MM-DD-<slug>/NN.png
- 自动序号 + 输出 markdown / HTML 引用语句
EOF
)"
```

---

## Task 2: 改造 modes/review/SKILL.md 加截图工作流与双清单

**Files:**
- Modify: `skills/pm/modes/review/SKILL.md`

- [ ] **Step 1: 读取现有内容**

```bash
cat skills/pm/modes/review/SKILL.md
```

确认现有结构（流程 → 视角 → 问题清单格式 → HTML 评审稿 → 验收节点 → 入口提示 → 退出）。

- [ ] **Step 2: 在「视角」与「问题分级」之间插入「截图取证」章节**

在 `## 产品审查的视角` 章节之后、`### 问题分级` 之前插入：

````markdown
## 截图取证（强制工具）

发现 UI / 交互 / 边界态问题时，**必须**截图作为证据。

**调用：**

```bash
# 普通选窗
bash skills/pm/shared/screenshot/capture.sh <module-slug>

# 延时截图（捕获 hover / 下拉展开 / 弹窗状态）
bash skills/pm/shared/screenshot/capture.sh <module-slug> --delay 5
```

脚本输出会同时给出 markdown 与 HTML 两套引用语句，复制到对应文档即可。

**配文规范（caption）：**

每张截图必须配一行 caption：

```
{对象} {问题或修复动作}
```

- 总长度 ≤ 25 字
- 不带 `@负责人`
- 范例：`策略列表 状态标签错位` / `菜单项 hover 加 bg-soft 高亮`

裸 `<img>` 无 caption 视为不合格。
````

- [ ] **Step 3: 在「问题清单格式」前插入「清单模式选择」**

在 `## 问题清单格式` 章节标题之前插入：

````markdown
## 清单模式选择（启动时强制确认）

review 模式启动时，向用户确认要哪种清单：

```
📋 审查报告格式：

A) 快速清单（推荐，默认）
   一条任务 = 一图 + 一句 caption
   适合：常规验收 / 内部团队 / 任务直接派单

B) 完整清单
   一条任务 = 一图 + caption + 位置 + 现象 + 影响 + 修改建议
   适合：跨团队对接 / 重要里程碑 / 需要保留上下文

回复 A 或 B（默认 A）。
```

选择记录在报告头部 `**模式**：快速 / 完整`，影响整份报告的格式（**禁止混用**）。

````

- [ ] **Step 4: 替换原「问题清单格式」章节**

删除原 `## 问题清单格式` 整个章节（含原始的 markdown 样板），用新的双模板替换。新内容如下：

````markdown
## 问题清单格式

### 共通规则

- 截图路径回溯两级：`../../pm/assets/...`（报告位于 `docs/superpowers/reviews/`）
- caption 不带 `@负责人`
- 整份报告统一一种模式，不混用

### 模式 A：快速清单（默认）

```markdown
# 产品审查报告：<模块名>

**日期**：YYYY-MM-DD · **分支**：<branch> · **commit**：<hash> · **模式**：快速

## 上轮问题复核（如有）

| ID | 问题 | 状态 |
|---|---|---|
| #1 | xxx | 已修 ✅ / 部分 / 未修 ❌ |

## P0（必修）

#### #1. 策略列表 状态标签错位
![](../../pm/assets/2026-05-08-strategy/01.png)
_行高收紧 + 状态标签右对齐_

#### #2. 空状态缺失
![](../../pm/assets/2026-05-08-strategy/02.png)
_补 illustration + "暂无策略，去新建"文案_

## P1（应修）

#### #3. Hover 无反馈
![](../../pm/assets/2026-05-08-strategy/03.png)
_菜单项 hover 加 bg-soft 高亮_

## P2（可选）
...

## 不修但记录的（架构/技术债）

- 列表分页性能（属架构改造，留 backlog）
```

强制规则：
- 每条任务：**一行标题 + 一张图 + 一行 caption**，到此为止
- 不写「现象 / 影响 / 证据 / 建议方向」四段式
- 标题就是任务名，开发看完能开干

### 模式 B：完整清单

```markdown
# 产品审查报告：<模块名>

**日期**：YYYY-MM-DD · **分支**：<branch> · **commit**：<hash> · **模式**：完整

## P0（必修）

#### #1. 策略列表 状态标签错位
![](../../pm/assets/2026-05-08-strategy/01.png)
_行高收紧 + 状态标签右对齐_

- **位置**：策略列表页 > 列表区 > 状态列
- **现象**：状态标签溢出列宽，遮挡运行次数与时间
- **影响**：用户难以快速判断策略运行结果
- **修改建议**：行高 36 → 32px、标签 padding-x 收紧到 8px、整列右对齐

#### #2. 空状态缺失
![](../../pm/assets/2026-05-08-strategy/02.png)
_补 illustration + "暂无策略，去新建"文案_

- **位置**：策略列表页 > 列表区（无数据时）
- **现象**：列表为空时只显示空白区域
- **影响**：新用户不知道下一步该做什么
- **修改建议**：加 SVG illustration（参考 design system empty-state）+ 主 CTA "去新建"
```

强制规则：
- 4 个补充字段全部必填，每条 ≤ 2 行
- 顺序固定：**位置 → 现象 → 影响 → 修改建议**
- **位置**用产品语言写：`{页面} > {区域} > {元素}`，不写代码路径
- 代码定位由开发对照截图 + 位置描述自行查找
- 不写「原因猜测 / 历史背景 / 改造方案对比」等延展内容
- 比快速清单多 4 行，**仍以"开发能直接动手"为目标**，不是技术文档

落库：`<项目根>/docs/superpowers/reviews/YYYY-MM-DD-<module>-review-report.md`
````

- [ ] **Step 5: 修改入口提示**

找到 `## 入口提示` 章节，替换为：

````markdown
## 入口提示

```
👔 PM · 产品验收

📂 项目：{project_name}
🎯 模式：审查代码 → 问题清单 → 逐题修复方案 → 合并评审稿
📋 流程：先看代码出问题清单，再针对每个问题做小型 brainstorm
🛠 工具：发现 UI/交互问题用 shared/screenshot 截图取证（含 --delay 捕获交互态）

约束：只看产品体验问题，不深挖技术债（技术问题会标记但不进入修复方案）。

请先选清单模式：
A) 快速清单（推荐）  B) 完整清单

然后告诉我：要审查哪个模块 / 哪个分支？
```
````

- [ ] **Step 6: 校验改动**

```bash
grep -c "截图取证\|清单模式选择\|模式 A\|模式 B" skills/pm/modes/review/SKILL.md
```
预期：≥ 4

- [ ] **Step 7: Commit**

```bash
git add skills/pm/modes/review/SKILL.md
git commit -m "$(cat <<'EOF'
feat(pm): review 模式加截图取证与双清单模式

- 截图取证强制章节，引导调用 shared/screenshot
- 启动时让用户选 快速 / 完整 两种清单
- 完整清单 4 个固定字段：位置 / 现象 / 影响 / 修改建议
- caption 配文规范 ≤ 25 字、不带 @负责人
EOF
)"
```

---

## Task 3: 改 html-review-template.md 加 figure CSS 与 JSON 字段

**Files:**
- Modify: `skills/pm/references/html-review-template.md`

- [ ] **Step 1: 找到 CSS 块末尾**

```bash
grep -n "edge-item h4\|^```$\|edge-item {" skills/pm/references/html-review-template.md | head -10
```

定位到 CSS 块末尾（`.edge-item h4 { ... }` 后的 `} ``` `）。

- [ ] **Step 2: 在 CSS 块末尾追加 .screenshot-figure 样式**

在 `.edge-item h4 { ... }` 块之后、CSS 闭合的 ` ``` ` 之前追加：

```css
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
}
```

- [ ] **Step 3: 修改 JSON Schema 加 fixes[] 字段**

找到 `## 结构化清单 JSON Schema` 章节内的 JSON 代码块。当前结构：

```
{
  "module": "...",
  ...
  "pages": [...],
  "edge_cases": [...]
}
```

在 `pages` 数组定义结尾的 `]` 之后、`"edge_cases"` 之前插入新字段（注意补逗号）：

```json
"fixes": [
  {
    "id": "string",
    "issue_id": "string",
    "title": "string",
    "screenshot": {
      "src": "string (相对 HTML 文件的路径，如 assets/2026-05-08-foo/01.png)",
      "caption": "string (≤25 字，{对象} {问题或修复动作})"
    },
    "fix_description": "string",
    "acceptance": ["string"]
  }
],
```

然后在 `## 结构化清单 JSON Schema` 章节标题下、JSON 代码块之前追加一段说明：

```markdown
**字段适用模式：**
- `pages[]`：`new` / `iterate` 模式必填
- `fixes[]`：`review` 模式必填（章节按问题分组而非页面）
- 同一份评审稿不同时使用 `pages` 与 `fixes`
```

- [ ] **Step 4: 校验改动**

```bash
grep -c "screenshot-figure\|fixes\[\]" skills/pm/references/html-review-template.md
grep -c "screenshot" skills/pm/references/html-review-template.md
```
预期 screenshot 出现 ≥ 5 次。

- [ ] **Step 5: Commit**

```bash
git add skills/pm/references/html-review-template.md
git commit -m "$(cat <<'EOF'
feat(pm): html-review 模板加 figure 截图样式与 JSON fixes 字段

- CSS 加 .screenshot-figure / .screenshot / figcaption 样式
- JSON Schema 加 fixes[].screenshot.{src, caption}
- 标注 fixes 字段仅 review 模式产出
EOF
)"
```

---

## Task 4: 改 shared/html-review/SKILL.md 描述截图嵌入

**Files:**
- Modify: `skills/pm/shared/html-review/SKILL.md`

- [ ] **Step 1: 找到「修复方案的 HTML 评审稿」章节**

```bash
grep -n "修复方案的 HTML 评审稿\|review.*评审稿" skills/pm/shared/html-review/SKILL.md
```

- [ ] **Step 2: 替换该章节内容**

把现有"修复方案的 HTML 评审稿"章节内容替换为：

````markdown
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
    <img src="assets/2026-05-08-sidebar/01.png" alt="侧栏菜单" class="screenshot" />
    <figcaption>菜单项 hover 加 bg-soft 高亮</figcaption>
  </figure>
  <div class="mock-frame"><!-- 修后 UI --></div>
  <div class="prd"><!-- 修后 PRD --></div>
</section>
```

### 截图合规检查（生成后强制）

生成 HTML 后**必须扫描**：

- 任何裸 `<img>` 元素（不在 `<figure class="screenshot-figure">` 内）→ 警告
- 任何 `<figure class="screenshot-figure">` 缺 `<figcaption>` 或 caption 内容为空 → 警告
- caption 包含 `@xxx` → 警告（违反 review 模式约定）

警告后允许用户决定是否补全。
````

- [ ] **Step 3: 校验**

```bash
grep -c "screenshot-figure\|figcaption\|fix-block" skills/pm/shared/html-review/SKILL.md
```
预期 ≥ 4

- [ ] **Step 4: Commit**

```bash
git add skills/pm/shared/html-review/SKILL.md
git commit -m "$(cat <<'EOF'
feat(pm): html-review 加 review 模式 figure 渲染与合规检查

- 修复方案区块用 <figure>/<figcaption> 渲染截图
- 生成后扫描裸 img、空 caption、@负责人违规
EOF
)"
```

---

## Task 5: 改 pm/SKILL.md 落库表

**Files:**
- Modify: `skills/pm/SKILL.md`

- [ ] **Step 1: 定位文档落库表**

```bash
grep -n "## 文档落库约定\|HTML 评审稿\|实施文档" skills/pm/SKILL.md
```

- [ ] **Step 2: 在表格新增 截图资源 行**

在「## 文档落库约定」表格中（在「实施文档」行下方、「产品审查报告」行上方）新增：

```markdown
| 截图资源 | `<项目根>/docs/pm/assets/YYYY-MM-DD-<module>/*.png` |
```

- [ ] **Step 3: 在 `.gitignore` 提醒段后新增一行**

定位现有文本（精确匹配，含反引号）：

```
提醒新项目把 `.superpowers/` 加到 `.gitignore`。
```

在该行后追加新行：

```markdown
注意：`docs/pm/assets/` **进 git**（评审稿是 PRD 权威源，截图同属 PRD）。
```

- [ ] **Step 4: 校验**

```bash
grep -c "截图资源\|docs/pm/assets" skills/pm/SKILL.md
```
预期 ≥ 2

- [ ] **Step 5: Commit**

```bash
git add skills/pm/SKILL.md
git commit -m "$(cat <<'EOF'
docs(pm): 落库表新增截图资源路径

- docs/pm/assets/YYYY-MM-DD-<module>/*.png 进 git
EOF
)"
```

---

## Task 6: 同步 README.md（视情况）+ make link + make validate

**Files:**
- Possibly Modify: `README.md`

- [ ] **Step 1: 检查 README 是否需要更新**

```bash
grep -n "review\|截图\|shared/" README.md | head -20
```

判定：
- 若 README 提到 pm 各模式的内部工作单元（shared/brainstorm 等），应在 shared 列表中加入 `screenshot`
- 若 README 只描述 4 模式名称不下钻 shared，可不动

- [ ] **Step 2: 如需修改，更新 README pm 描述段**

在 README 关键子 skill 流水线段中，找到 `pm` 那一行，把 `shared/{brainstorm,html-review,implementation-spec,demo-builder}` 改为 `shared/{brainstorm,html-review,implementation-spec,demo-builder,screenshot}`。

如不需修改，跳过此步。

- [ ] **Step 3: 运行 make link**

```bash
cd ~/Developer/claude-code-skills && make link
```
预期：所有 skill 符号链接成功，包含 `pm`。

- [ ] **Step 4: 运行 make validate**

```bash
cd ~/Developer/claude-code-skills && make validate
```
预期：`✅ All skills validated successfully!`

- [ ] **Step 5: Commit（如 README 改了）**

```bash
git add README.md
git commit -m "$(cat <<'EOF'
docs(readme): 同步 pm 子 skill 列表新增 screenshot

- shared 子 skill 增加 screenshot
EOF
)"
```

如 README 未改，跳过 commit。

---

## Task 7: whale-flow 项目实测端到端

**Files:**
- 临时测试，无持久产出

- [ ] **Step 1: 切换到 whale-flow 项目**

```bash
cd /Users/kk/Development/whale-flow
```

- [ ] **Step 2: 启动 whale-flow client（新终端窗口）**

```bash
# 用户在另一个终端执行
cd /Users/kk/Development/whale-flow
npm run dev:client
```
等待客户端窗口出现。

- [ ] **Step 3: 实测普通截图**

```bash
cd /Users/kk/Development/whale-flow
bash ~/Developer/claude-code-skills/skills/pm/shared/screenshot/capture.sh test-capture
```

预期行为：
1. 鼠标变成相机十字（按空格切窗口模式）
2. 点击 whale-flow 主窗口 → 截图
3. 终端打印：
   - `✅ 已保存：docs/pm/assets/<日期>-test-capture/01.png`
   - markdown 引用语句
   - HTML 引用语句

- [ ] **Step 4: 验证文件存在与序号**

```bash
ls /Users/kk/Development/whale-flow/docs/pm/assets/$(date +%Y-%m-%d)-test-capture/
```
预期：`01.png`

- [ ] **Step 5: 实测 --delay 延时截图**

```bash
bash ~/Developer/claude-code-skills/skills/pm/shared/screenshot/capture.sh test-capture --delay 5
```

操作：
1. 看到 `⏱ 5s 后自动截窗口...` 提示
2. 5 秒内手动 hover whale-flow 上某个菜单或按钮
3. 5 秒到自动截图

- [ ] **Step 6: 验证序号自增到 02**

```bash
ls /Users/kk/Development/whale-flow/docs/pm/assets/$(date +%Y-%m-%d)-test-capture/
```
预期：`01.png  02.png`

- [ ] **Step 7: 验证终端引用语句格式**

人眼检查 Step 3 / Step 5 终端输出，确认：
- markdown：`![](../../pm/assets/<日期>-test-capture/0N.png)` 后面跟 `_{对象} {问题或修复动作}_`
- HTML：`<figure class="screenshot-figure">` + `<img src="assets/...">` + `<figcaption>...</figcaption>`

- [ ] **Step 8: 清理测试文件**

```bash
rm -rf /Users/kk/Development/whale-flow/docs/pm/assets/$(date +%Y-%m-%d)-test-capture/
# 如果 docs/pm/assets 目录是空的也清掉
rmdir /Users/kk/Development/whale-flow/docs/pm/assets 2>/dev/null || true
rmdir /Users/kk/Development/whale-flow/docs/pm 2>/dev/null || true
```

- [ ] **Step 9: 不需要 commit**（whale-flow 仓库不在本次工作范围）

---

## Task 8: 最终验收

- [ ] **Step 1: 检查 claude-code-skills 工作区干净**

```bash
cd ~/Developer/claude-code-skills && git status
```
预期：whale-flow memory 的修改还在（与本次无关），其他都已 commit。

- [ ] **Step 2: 查看本次所有 commit**

```bash
cd ~/Developer/claude-code-skills && git log --oneline main ^origin/main
```
预期：5-7 条 commit（spec + 5-6 个实施 commit）。

- [ ] **Step 3: 校验对照 spec 验收清单**

逐条对照 `docs/plans/2026-05-08-pm-review-screenshot-design.md` § 7 验收标准，确认全部勾选。

- [ ] **Step 4: 通知用户完成**

向用户报告：
- 已完成的 commit hash
- 实测过的能力
- whale-flow 项目可以开始使用

---

## 备注

### Win 端扩展点

后续若加 Windows 支持：

- 新建 `skills/pm/shared/screenshot/capture.ps1`，调 `nircmd savescreenshotwin`
- `capture.sh` 在 `uname` 检查后改为路由：Win 端调 PowerShell 脚本
- SKILL.md 加 Win 用法

### 不在本计划范围

- 图上标注（红框/箭头/编号）
- 自动驱动应用交互（属测试模式范畴）
- iOS / Android 真机截图
