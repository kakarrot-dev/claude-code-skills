#!/bin/bash
# capture.sh - macOS 截图封装(APM 版)
# 用法：capture.sh <module-slug> [--delay <秒>] [--seq <序号>]
# assets 基目录：环境变量 APM_ASSETS_DIR(默认 outputs/assets)，协调器可设为 outputs/<project>/assets

set -e

# 平台检查
if [[ "$(uname)" != "Darwin" ]]; then
  echo "❌ 当前仅支持 macOS。Win 端请等后续扩展(capture.ps1)"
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
    --delay)
      [[ -n "${2:-}" ]] || { echo "❌ --delay 需要一个整数值"; exit 1; }
      DELAY="$2"; shift 2 ;;
    --seq)
      [[ -n "${2:-}" ]] || { echo "❌ --seq 需要一个整数值"; exit 1; }
      SEQ_ARG="$2"; shift 2 ;;
    *) echo "未知参数：$1"; exit 1 ;;
  esac
done

# 校验 DELAY 为非负整数
if [ -n "$DELAY" ] && ! [[ "$DELAY" =~ ^[0-9]+$ ]]; then
  echo "❌ --delay 必须是非负整数(实际：$DELAY)"
  exit 1
fi

# 校验 SEQ_ARG 为非负整数
if [ -n "$SEQ_ARG" ] && ! [[ "$SEQ_ARG" =~ ^[0-9]+$ ]]; then
  echo "❌ --seq 必须是非负整数(实际：$SEQ_ARG)"
  exit 1
fi

PROJECT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
ASSETS_BASE="${APM_ASSETS_DIR:-outputs/assets}"
DATE=$(date +%Y-%m-%d)
SLUG="$DATE-$MODULE"
DIR="$PROJECT_ROOT/$ASSETS_BASE/$SLUG"
mkdir -p "$DIR"

# 自动序号
if [ -z "$SEQ_ARG" ]; then
  NEXT=$(find "$DIR" -maxdepth 1 -name '*.png' | wc -l | tr -d '[:space:]')
  SEQ=$(printf "%02d" $((NEXT + 1)))
else
  SEQ=$(printf "%02d" "$SEQ_ARG")
fi

OUT="$DIR/$SEQ.png"

# 截图
if [ -n "$DELAY" ]; then
  echo "⏱  ${DELAY}s 后自动全屏截图，请尽快触发交互状态(hover / 展开菜单 / 弹窗等)"
  echo "   提示：截图后可手动裁剪到目标窗口"
  screencapture -T "$DELAY" "$OUT"
else
  screencapture -i -W "$OUT"
fi

if [ ! -f "$OUT" ]; then
  echo "❌ 截图取消或失败(若是权限问题：系统设置 → 隐私与安全性 → 屏幕录制 → 勾选当前终端)"
  exit 1
fi

REL_FROM_ROOT="$ASSETS_BASE/$SLUG/$SEQ.png"

echo "✅ 已保存：$REL_FROM_ROOT"
echo ""
echo "Markdown 报告(outputs/<project>/stage-N/*.md)引用："
echo "![](../assets/$SLUG/$SEQ.png)"
echo "_{对象} {问题或修复动作}_"
echo ""
echo "HTML 正式版(outputs/<project>/stage-N/*.html)引用："
echo "<figure class=\"screenshot-figure\">"
echo "  <img class=\"screenshot\" src=\"../assets/$SLUG/$SEQ.png\" alt=\"\" />"
echo "  <figcaption>{对象} {问题或修复动作}</figcaption>"
echo "</figure>"
