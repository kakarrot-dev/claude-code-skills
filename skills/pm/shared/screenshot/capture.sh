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
    --delay)
      [[ -n "${2:-}" ]] || { echo "❌ --delay 需要一个整数值"; exit 1; }
      DELAY="$2"; shift 2 ;;
    --seq)
      [[ -n "${2:-}" ]] || { echo "❌ --seq 需要一个整数值"; exit 1; }
      SEQ_ARG="$2"; shift 2 ;;
    *) echo "未知参数：$1"; exit 1 ;;
  esac
done

PROJECT_ROOT=$(git rev-parse --show-toplevel 2>/dev/null || pwd)
DATE=$(date +%Y-%m-%d)
SLUG="$DATE-$MODULE"
DIR="$PROJECT_ROOT/docs/pm/assets/$SLUG"
mkdir -p "$DIR"

# 校验 SEQ_ARG 为非负整数
if [ -n "$SEQ_ARG" ] && ! [[ "$SEQ_ARG" =~ ^[0-9]+$ ]]; then
  echo "❌ --seq 必须是非负整数（实际：$SEQ_ARG）"
  exit 1
fi

# 自动序号
if [ -z "$SEQ_ARG" ]; then
  NEXT=$(find "$DIR" -maxdepth 1 -name '*.png' | wc -l | tr -d '[:space:]')
  SEQ=$(printf "%02d" $((NEXT + 1)))
else
  SEQ=$(printf "%02d" "$SEQ_ARG")
fi

OUT="$DIR/$SEQ.png"

# 校验 DELAY 为非负整数
if [ -n "$DELAY" ] && ! [[ "$DELAY" =~ ^[0-9]+$ ]]; then
  echo "❌ --delay 必须是非负整数（实际：$DELAY）"
  exit 1
fi

# 截图
if [ -n "$DELAY" ]; then
  echo "⏱  ${DELAY}s 后自动全屏截图，请尽快触发交互状态（hover / 展开菜单 / 弹窗等）"
  echo "   提示：截图后可手动裁剪到目标窗口"
  screencapture -T "$DELAY" "$OUT"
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
