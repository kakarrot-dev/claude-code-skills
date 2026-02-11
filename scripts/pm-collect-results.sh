#!/bin/bash

# PM Skill 并行任务结果汇总脚本
# 用法: ./pm-collect-results.sh /tmp/pm-tasks/20260211-143000

OUTPUT_DIR=$1

if [ -z "$OUTPUT_DIR" ]; then
  echo "❌ 请提供输出目录路径"
  echo "用法: $0 <output-dir>"
  exit 1
fi

if [ ! -d "$OUTPUT_DIR" ]; then
  echo "❌ 目录不存在: $OUTPUT_DIR"
  exit 1
fi

echo "┌────────────────────────────────────────┐"
echo "│  📊 PM Skill 并行任务汇总               │"
echo "└────────────────────────────────────────┘"
echo ""

# 检查各个任务的状态
COMPLETED=0
TOTAL=0

for role in architect designer developer; do
  TOTAL=$((TOTAL + 1))
  LOG_FILE="$OUTPUT_DIR/${role}.log"

  if [ -f "$LOG_FILE" ]; then
    # 检查文件是否有内容
    if [ -s "$LOG_FILE" ]; then
      echo "✅ ${role} 任务完成"
      echo "   📄 日志: $LOG_FILE"

      # 获取文件行数
      LINES=$(wc -l < "$LOG_FILE")
      echo "   📏 输出行数: $LINES"

      # 尝试提取 JSON 输出
      JSON_START=$(grep -n '"document_path"\|"branch"\|"design_highlights"' "$LOG_FILE" | head -1 | cut -d: -f1)
      if [ ! -z "$JSON_START" ]; then
        echo "   📋 有结构化输出"
        # 提取从 JSON 开始到文件末尾
        tail -n +$JSON_START "$LOG_FILE" | head -30 | grep -E '(document_path|branch|key_decisions|design_highlights|implementation_notes)' | sed 's/^/   /'
      fi

      COMPLETED=$((COMPLETED + 1))
      echo ""
    else
      echo "⏳ ${role} 任务进行中（日志为空）..."
      echo ""
    fi
  else
    echo "❌ ${role} 任务未启动"
    echo "   文件不存在: $LOG_FILE"
    echo ""
  fi
done

echo "┌────────────────────────────────────────┐"
echo "│  📈 汇总统计                            │"
echo "└────────────────────────────────────────┘"
echo "完成: $COMPLETED / $TOTAL"
echo "目录: $OUTPUT_DIR"
echo ""

# 列出所有日志文件
echo "📁 所有日志文件:"
ls -lh "$OUTPUT_DIR"/*.log 2>/dev/null || echo "   无日志文件"
echo ""

# 提供后续操作建议
if [ $COMPLETED -eq $TOTAL ]; then
  echo "✅ 所有任务已完成！"
  echo ""
  echo "💡 后续操作:"
  echo "   1. 查看详细日志: cat $OUTPUT_DIR/{role}.log"
  echo "   2. 验收产出: 检查各角色产出的文档和代码"
  echo "   3. 清理日志: rm -rf $OUTPUT_DIR"
elif [ $COMPLETED -gt 0 ]; then
  echo "⏳ 部分任务完成，继续等待..."
  echo ""
  echo "💡 实时监控:"
  echo "   tail -f $OUTPUT_DIR/architect.log"
  echo "   tail -f $OUTPUT_DIR/designer.log"
  echo "   tail -f $OUTPUT_DIR/developer.log"
else
  echo "❌ 任务尚未开始或失败"
  echo ""
  echo "💡 检查项:"
  echo "   1. 确认终端窗口已打开"
  echo "   2. 检查错误日志"
  echo "   3. 手动启动任务"
fi
