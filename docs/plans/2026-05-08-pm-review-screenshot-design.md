# pm:review 截图能力 · 设计文档

**日期**：2026-05-08
**作者**：PM Skill 维护者
**状态**：设计稿（待实施）
**关联**：`skills/pm/modes/review/SKILL.md`

## 1. 背景

`pm:review` 模式在产品验收时产出两份文档：

- **审查报告**（markdown）：`docs/superpowers/reviews/YYYY-MM-DD-<module>-review-report.md`
- **修复方案评审稿**（HTML）：`docs/pm/YYYY-MM-DD-<module>-review.html`

目前问题"证据"字段只能写 `file_path:line` + 文字描述。对于 Web、Electron、移动 app 这类有视觉表现的产品，纯文字描述对走查者不够直观，**截图能极大降低沟通成本**。

首批落地场景：whale-flow（macOS Electron 应用）。

## 2. 目标与非目标

### 目标

- 在 `pm:review` 流程中支持把当前应用窗口截图嵌入两份产出文档
- 截图自动落库到项目 `docs/pm/assets/` 下，跟随 git
- 命令简单（一行 shell），不依赖外部包
- 支持 **延时截图**（`--delay N`）以捕获 hover/下拉/弹窗等交互状态
- macOS 全覆盖，Win 留扩展位
- 审查报告**双清单模式**：
  - **快速清单**（默认）：一图 + 一句 caption = 一条可指派任务
  - **完整清单**：在快速清单基础上补 4 个固定字段（位置 / 现象 / 影响 / 修改建议）
- 两种模式都以"开发能直接动手"为目标，不写延展叙事

### 非目标（YAGNI）

- ❌ 图上标注（红框/箭头/编号） —— 用户明确表示不做
- ❌ Caption 里写负责人 `@xxx` —— 任务指派走 git/Linear/PR
- ❌ Win/Linux 端 —— 留 TODO，需求明确再加
- ❌ 自动巡检 / 自动驱动应用交互 —— 属测试模式范畴，本次不做
- ❌ iOS / Android 真机截图 —— 不在 review 模式范围
- ❌ 长篇叙事文档 —— 报告就是任务清单，不是产品说明书
- ❌ 在一份报告里混用快速 + 完整模式

## 3. 用户旅程

走查 whale-flow 客户端时：

```
1. 审查员启动 dev 模式（npm run dev）
2. 走查发现"侧栏菜单 hover 状态没反馈"
3. 在 review 流程中执行：
     bash skills/pm/shared/screenshot/capture.sh sidebar-hover
4. macOS 弹出"点选窗口"模式（鼠标变十字 + 空格切窗口）
5. 点 whale-flow 主窗口 → 截图保存
6. 终端输出相对路径：docs/pm/assets/2026-05-08-sidebar/01.png
7. 审查员把路径粘到审查报告 #1 问题的"证据"字段
```

整个动作 5-10 秒，不打断思路。

## 4. 架构改动

### 4.1 新增 shared skill：`shared/screenshot/`

```
skills/pm/shared/screenshot/
├── SKILL.md          # 触发说明 + 使用规范
└── capture.sh        # macOS screencapture 封装
```

**`capture.sh` 行为：**

```bash
#!/bin/bash
# 用法：capture.sh <module-slug> [--delay <秒>] [--seq <序号>]
# 参数：
#   module-slug: 模块名 kebab-case（如 sidebar-hover）
#   --delay N:   延时 N 秒后截图，期间审查员可触发 hover/下拉/弹窗等交互状态
#   --seq N:     指定序号；不填自动取目录下下一个数字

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

# macOS 截图模式
if [ -n "$DELAY" ]; then
  echo "⏱  ${DELAY}s 后自动截窗口，请尽快触发交互状态（hover / 展开菜单 / 弹窗等）"
  screencapture -T "$DELAY" -W "$OUT"
else
  # 交互式选窗（鼠标十字 / 空格切窗口模式 / Esc 取消）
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

**关键设计点：**

- `screencapture -i -W`：交互式 + 强制窗口选择模式（鼠标变十字、空格切窗口、Esc 取消）
- 路径基准是 git 根，未在 git 仓时降级到 cwd
- 输出的相对路径直接可粘到 markdown / HTML
- 自动序号避免覆盖：扫描目录现有 png 数量 + 1
- 不做任何后处理（无标注、无压缩、无水印）

### 4.2 修改：`modes/review/SKILL.md`

新增章节"截图取证"，插入在"问题清单格式"之前。说明：

- 何时截图（发现 UI / 交互 / 边界态问题时）
- 怎么调脚本（含 `--delay` 截交互态）
- 怎么把路径粘到报告

#### 清单模式选择（启动时强制确认）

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

选择记录在报告头部 `**模式**：快速 / 完整`，影响整份报告的格式（不混用）。

#### 模式 A：快速清单（默认）

```markdown
# 产品审查报告：<模块名>

**日期**：YYYY-MM-DD · **分支**：<branch> · **commit**：<hash> · **模式**：快速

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

## 不修（记录）

- 列表分页性能（属架构改造，留 backlog）
```

强制规则：
- 每条任务：**一行标题 + 一张图 + 一行 caption**，到此为止
- 不写四段式
- 标题就是任务名，开发看完能开干

#### 模式 B：完整清单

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
- 不写"原因猜测 / 历史背景 / 改造方案对比"等延展内容
- 比快速清单多 4 行，**仍以"开发能直接动手"为目标**，不是技术文档

#### 共通规则

- 路径回溯两级：`../../pm/assets/...`
- caption 不带 `@负责人`
- 整份报告统一一种模式，不混用

### 4.3 修改：`shared/html-review/SKILL.md` + `references/html-review-template.md`

HTML 评审稿在 review 模式下，每个"问题区块"的"现象重述"段使用 `<figure>` + `<figcaption>` 结构：

```html
<section class="fix-block" id="fix-1">
  <h3>#1 侧栏菜单 hover 无反馈</h3>
  <figure class="screenshot-figure">
    <img src="assets/2026-05-08-sidebar/01.png" alt="侧栏菜单" class="screenshot" />
    <figcaption>菜单项 hover 加 bg-soft 高亮</figcaption>
  </figure>
  <div class="mock-frame"><!-- 修后 UI --></div>
  <div class="prd"><!-- 修后 PRD（精简：仅关键交互 + 验收） --></div>
</section>
```

CSS 加两段（参见 § 4.5 完整定义）：

```css
.screenshot {
  max-width: 100%;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  display: block;
}
.screenshot-figure { margin: 16px 0; }
.screenshot-figure figcaption {
  margin-top: 6px;
  font-size: 13px;
  color: #6b7280;
  line-height: 1.5;
}
```

JSON Schema（`pm-spec`）的 `fixes[]` 每项加可选字段：

```json
{
  "screenshot": {
    "src": "assets/2026-05-08-sidebar/01.png",
    "caption": "菜单项 hover 加 bg-soft 高亮"
  }
}
```

`screenshot` 整个字段可为 `null`；如不为 null，`caption` 为必填。

### 4.4 修改：`pm/SKILL.md`

文档落库表新增一行：

| 截图资源 | `<项目根>/docs/pm/assets/YYYY-MM-DD-<module>/*.png` |

提示新项目把 `docs/pm/assets/` 加入 git（不放 .gitignore）。

## 4.5 截图配文约定（强制）

> 截图**必须配一行简短文案**。整篇文档不写大段叙事，核心是给开发**快速指派任务**：一图 + 一句话 = 一条可干的活。

### 格式

```
{对象} {问题或修复动作}
```

- **对象**：UI 名词（"策略列表"、"侧栏菜单"、"空状态"）
- **问题或修复动作**：一句话 ≤ 20 字
  - 审查报告写"现状问题"
  - 评审稿写"修后改动"
- **总长度** ≤ 25 字，不啰嗦
- **不写负责人** —— 任务指派靠 git/Linear/PR 等渠道，文档保持纯净

### 范例

| 场景 | 文案 |
|---|---|
| 审查报告 · 任务名 | `策略列表 状态标签错位` |
| 审查报告 · caption | `行高收紧 + 状态标签右对齐` |
| 审查报告 · 边界态 | `空状态缺 illustration + 文案` |
| HTML 评审稿 · 修后 | `菜单项 hover 加 bg-soft 高亮` |

### 渲染样式

**Markdown（审查报告）：**

```markdown
![](../../pm/assets/2026-05-08-strategy/01.png)
_行高收紧 + 状态标签右对齐_
```

斜体文字紧贴图片下方。Github / VSCode / Obsidian 渲染都兼容。

**HTML（评审稿）：**

```html
<figure class="screenshot-figure">
  <img src="assets/2026-05-08-strategy/01.png" alt="策略列表" class="screenshot" />
  <figcaption>行高收紧 + 状态标签右对齐</figcaption>
</figure>
```

CSS（追加到 html-review-template.md）：

```css
.screenshot-figure {
  margin: 16px 0;
}
.screenshot-figure figcaption {
  margin-top: 6px;
  font-size: 13px;
  color: #6b7280;
  line-height: 1.5;
}
```

### 强制规则

- 没有 caption 的截图视为不合格，html-review 生成时若发现裸 `<img>` 应警告
- caption 写"截图 1"、"图示"等无信息内容 → 等同没写
- 25 字超限拆成两条（多张图）
- caption 不带 `@负责人`

## 5. 文件存储约定

```
<项目根>/docs/pm/
├── 2026-05-08-sidebar-review.html       # 评审稿
└── assets/
    └── 2026-05-08-sidebar/               # 跟评审稿同 slug
        ├── 01.png
        ├── 02.png
        └── 03.png
```

**为什么进 git：**

- 评审稿是 PRD 的权威源，截图是 PRD 的一部分
- 团队 review 文档需要看到图
- 单图 < 1MB，PR 体积可控
- 不进 git 的话 markdown / HTML 引用会失效

**注意事项：**

- 单次 review 通常 5-15 张图，总体积 < 10MB
- 超过这个量级（罕见），考虑分子模块拆 review

## 6. 边界与限制

### 6.1 平台限制

- **首期仅 macOS**。`screencapture` 是 macOS 系统命令
- `capture.sh` 第一行检查 `uname`，非 Darwin 直接退出码 2 + 提示
- 后期 Win 扩展：写 `capture.ps1` 调用 `nircmd savescreenshotwin`，由 SKILL.md 路由

### 6.2 截图取消

- 用户按 Esc 或不点任何窗口 → 没产出文件 → 脚本报错退出
- 不影响 review 流程，重新调一次即可

### 6.3 隐私 / 敏感数据

- 截图可能包含真实账号、token、用户数据
- SKILL.md 提醒：截图前关闭含敏感信息的窗口或脱敏
- 不做自动脱敏（识别复杂、易误伤）

## 7. 验收标准

- [ ] `bash skills/pm/shared/screenshot/capture.sh test-module` 能在 macOS 上正常截窗口并落库
- [ ] `bash skills/pm/shared/screenshot/capture.sh test-module --delay 5` 能延时 5 秒后自动截窗口
- [ ] 截图路径符合 `<project-root>/docs/pm/assets/YYYY-MM-DD-test-module/01.png`
- [ ] 二次调用同 module 自动递增序号到 `02.png`
- [ ] 终端输出包含 markdown / HTML 两套引用语句，且都带 caption 占位符
- [ ] `pm:review` SKILL.md 内有完整的截图工作流说明（含 caption 配文规范、延时截图）
- [ ] `pm:review` 启动时会让用户选"快速 / 完整"清单模式
- [ ] 两种清单模板都在 SKILL.md 内有完整示例，禁止混用
- [ ] HTML 评审稿模板有 `.screenshot-figure` + `figcaption` CSS + `fixes[].screenshot.{src,caption}` JSON 字段
- [ ] `pm/SKILL.md` 文档落库表更新
- [ ] 在 whale-flow 项目实测一次 review，至少 1 张截图嵌入审查报告 + 1 张嵌入 HTML 评审稿，**两处都带合规 caption**
- [ ] `make validate` 通过
- [ ] `make link` 后 `/pm` 能看到 review 模式说明里的截图能力

## 8. 不做（明确）

- ❌ 标注（用户已确认）
- ❌ 截图压缩 / 格式转换（PNG 默认够用）
- ❌ 自动 OCR 提取截图文字
- ❌ 截图与代码 file_path:line 自动关联
- ❌ Win / Linux 首期支持

## 9. 后续扩展占位

- **Win 端**：新建 `capture.ps1`，SKILL.md 按 `uname` 路由
- **可选标注**：如果将来需求出现，再加 `annotate.html` localhost 标注器
- **新模式**：`pm:new` / `pm:iterate` 的竞品参考也能复用截图脚本（路径改为 `docs/pm/assets/competitors/`）

## 10. 改动文件清单

| 文件 | 类型 | 说明 |
|---|---|---|
| `skills/pm/shared/screenshot/SKILL.md` | 新建 | 子 skill 入口 |
| `skills/pm/shared/screenshot/capture.sh` | 新建 | macOS 截图脚本 |
| `skills/pm/modes/review/SKILL.md` | 修改 | 加截图工作流 + 报告模板新增"截图"字段 |
| `skills/pm/shared/html-review/SKILL.md` | 修改 | review 模式下 HTML 评审稿加截图渲染 |
| `skills/pm/references/html-review-template.md` | 修改 | 加 `.screenshot` CSS + JSON Schema 字段 |
| `skills/pm/SKILL.md` | 修改 | 文档落库表加 `assets/` |
| `README.md` | 修改 | 如有 skill 列表说明，同步更新 |
