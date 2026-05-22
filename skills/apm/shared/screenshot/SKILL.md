---
name: apm:screenshot
description: macOS 桌面应用与浏览器窗口截图工具。封装 screencapture，支持交互式选窗与延时截图(捕获 hover/下拉/弹窗交互态)，自动落库到 outputs/<project>/assets/，输出可直接复制的 markdown 与 HTML 引用语句。服务阶段 6 自检 / 阶段 7 取证 / 阶段 8 附录。
user-invocable: false
---

# 截图工具(screenshot)

> 服务阶段 6 自检、阶段 7 取证、阶段 8 附录。本部件不直接面向用户。改造自 pm `screenshot`。

## 角色

封装 macOS 系统命令 `screencapture`，一行命令完成「截窗 → 落库 → 输出引用语句」。

## 输入(capture.sh 命令行参数)

- `<module-slug>`：模块名 kebab-case，如 `student-home`
- `--delay <秒>`：可选，延时 N 秒后自动截图(捕获 hover/弹窗交互态)
- `--seq <序号>`：可选，强制指定序号；不填自动取目录下下一个数字
- 环境变量 `APM_ASSETS_DIR`：可选，覆盖 assets 基目录(默认 `outputs/assets`)。协调器可设为 `outputs/<project>/assets` 以匹配交付物约定。

## 输出

- 截图文件：`<项目根>/<APM_ASSETS_DIR>/<YYYY-MM-DD>-<slug>/NN.png`(默认 `outputs/assets/...`)
- 终端打印：相对路径 + 两套引用语句(Markdown 报告 / HTML 正式版)

## 使用示例

```bash
# 普通交互式选窗(点击目标窗口即可)
bash shared/screenshot/capture.sh student-home

# 延时 5 秒，倒计时结束后自动全屏截图，期间可手动 hover / 展开下拉
bash shared/screenshot/capture.sh student-home --delay 5

# 指定 assets 基目录(匹配 outputs/<project>/assets)
APM_ASSETS_DIR=outputs/myproj/assets bash shared/screenshot/capture.sh student-home
```

## 配文规范(强制)

每张截图配一行 caption：`{对象} {问题或修复动作}`，总长 ≤ 25 字，不带 `@负责人`。范例：`学生首页 AI 在场标识缺失` / `批改卡 加「待老师复核」标`。裸 `<img>` 无 caption 视为不合格。

## capability 契约 fallback

截图工具不可用(无权限/非 macOS)时：**保留文字证据并在正文标注「截图缺失」**；**阶段 7 不得因此伪造证据**。

## 环境前置(macOS 权限)

`screencapture` 需终端进程拥有 **屏幕录制** 权限，否则报 `could not create image from display`。授权：系统设置 → 隐私与安全性 → 屏幕录制 → 勾选当前终端 App → 重启该 App。未授权时脚本检测到截图未生成会退出码 1。

## 平台限制

首期仅 macOS(`uname` 非 Darwin 退出码 2)。Win/Linux 留扩展位。

## 隐私提醒

截图前关闭含 token / 真实账号 / 未成年人敏感信息的窗口或脱敏。本工具不做自动脱敏。

## 退出

把截图相对路径与引用语句打印到终端，供阶段 6/7/8 手动复制到对应文档。
