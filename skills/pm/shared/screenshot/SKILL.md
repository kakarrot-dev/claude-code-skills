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
# 普通交互式选窗（直接进入窗口选择模式，点击目标窗口即可）
bash skills/pm/shared/screenshot/capture.sh strategy-list

# 延时 5 秒，倒计时结束后自动【全屏】截图，期间可手动 hover / 展开下拉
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

## 环境前置（macOS 权限）

`screencapture` 需要终端进程拥有 **Screen Recording** 权限，否则会报：

```
could not create image from display
```

授权方法：

1. 打开 **系统设置 → 隐私与安全性 → 屏幕录制**
2. 把当前终端 App（Terminal / iTerm / Warp / 或 Claude Code 所在的 IDE）打勾
3. 退出并重启该终端 App
4. 再次调用 capture.sh 验证

未授权时脚本检测到截图文件未生成，会退出码 1 + 报 `❌ 截图取消或失败`。

## 平台限制

- **首期仅 macOS**。`uname` 检查非 Darwin 直接退出码 2
- Win / Linux 留扩展位（`capture.ps1` 等）

## 隐私提醒

截图前关闭含 token / 真实账号 / 用户敏感信息的窗口或脱敏。本 skill 不做自动脱敏。

## 退出

把截图相对路径与引用语句打印到终端，供审查员手动复制粘贴到对应文档。
