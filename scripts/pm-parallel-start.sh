#!/bin/bash

# PM Skill 并行任务启动脚本
# 用法: ./pm-parallel-start.sh "需求描述" [architect|designer|developer|all]

REQUIREMENT=$1
ROLES=${2:-all}
REPO_ROOT=$(cd "$(dirname "$0")/.." && pwd) || exit 1

if [ -z "$REQUIREMENT" ]; then
  echo "❌ 请提供需求描述"
  echo "用法: $0 \"需求描述\" [architect|designer|developer|all]"
  echo ""
  echo "示例:"
  echo "  $0 \"开发内容日历功能\" all"
  echo "  $0 \"设计用户列表界面\" designer"
  echo "  $0 \"分析竞品功能\" architect"
  exit 1
fi

# 创建时间戳和输出目录
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
OUTPUT_DIR="/tmp/pm-tasks/$TIMESTAMP"
mkdir -p "$OUTPUT_DIR"

echo "┌────────────────────────────────────────┐"
echo "│  🚀 PM Skill 并行任务启动               │"
echo "└────────────────────────────────────────┘"
echo ""
echo "📋 需求: $REQUIREMENT"
echo "👥 角色: $ROLES"
echo "📁 输出: $OUTPUT_DIR"
echo ""

# 启动函数
start_role() {
  local role=$1
  local role_name=$2
  local emoji=$3

  echo "启动 $emoji $role_name..."

  local command
  printf -v command 'cd %q && echo %q && echo %q && echo %q && echo %q && echo %q && echo && claude code /pm:%q > %q 2>&1' \
    "$REPO_ROOT" "━━━━━━━━━━━━━━━━━━━━━━━━━━━━" "$emoji $role_name" "📋 需求: $REQUIREMENT" \
    "📁 输出: $OUTPUT_DIR/$role.log" "━━━━━━━━━━━━━━━━━━━━━━━━━━━━" "$role" "$OUTPUT_DIR/$role.log"
  osascript - "$command" <<'APPLESCRIPT' || exit 1
on run argv
  tell application "Terminal" to do script (item 1 of argv)
end run
APPLESCRIPT

  echo "   ✅ 终端已打开"
  echo "   📄 日志: $OUTPUT_DIR/${role}.log"
  echo ""
}

# 根据参数启动对应角色
case $ROLES in
  architect)
    start_role "architect" "需求架构师" "🔍"
    ;;
  designer)
    start_role "designer" "产品设计师" "🎨"
    ;;
  developer)
    start_role "developer" "原型工程师" "⚙️"
    ;;
  all)
    start_role "architect" "需求架构师" "🔍"
    sleep 1
    start_role "designer" "产品设计师" "🎨"
    sleep 1
    start_role "developer" "原型工程师" "⚙️"
    ;;
  *)
    echo "❌ 未知角色: $ROLES"
    echo "支持的角色: architect, designer, developer, all"
    exit 1
    ;;
esac

echo "┌────────────────────────────────────────┐"
echo "│  ✅ 启动完成                            │"
echo "└────────────────────────────────────────┘"
echo ""
echo "💡 后续操作:"
echo ""
echo "1️⃣  实时查看进度:"
echo "   tail -f $OUTPUT_DIR/architect.log"
echo "   tail -f $OUTPUT_DIR/designer.log"
echo "   tail -f $OUTPUT_DIR/developer.log"
echo ""
echo "2️⃣  查看所有任务状态:"
printf '   %q %q\n' "$REPO_ROOT/scripts/pm-collect-results.sh" "$OUTPUT_DIR"
echo ""
echo "3️⃣  使用 tmux 分屏监控:"
echo "   tmux new-session -s pm-monitor"
echo "   # 然后在 tmux 中分屏查看日志"
echo ""
echo "📁 输出目录: $OUTPUT_DIR"
