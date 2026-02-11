# PM Skill 并行执行示例

## 概述

本文档展示如何使用 PM Skill 的并行模式，在新终端中同时执行多个子 skill，提高工作效率。

---

## 使用场景

### 场景 1：新功能开发（完整流程并行）

**需求：**开发"内容日历"功能

**传统串行方式（60分钟）：**
```
需求架构师（20分钟）→ 产品设计师（20分钟）→ 原型工程师（20分钟）
```

**并行方式（25分钟）：**
```
需求架构师 ∥ 产品设计师 ∥ 原型工程师
（同时进行，各20分钟）+ 汇总（5分钟）
```

**启动命令：**
```bash
# 调用 PM skill
/pm

# 产品经理会分析需求后询问：
# "这个需求可以拆分成 3 个并行任务，是否使用并行模式？"

# 选择"是"后，产品经理会执行：

TIMESTAMP=$(date +%Y%m%d-%H%M%S)
OUTPUT_DIR="/tmp/pm-tasks/$TIMESTAMP"
mkdir -p $OUTPUT_DIR

# 在新终端1：需求架构师
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/skillsets && echo '任务：分析内容日历需求' && claude code /pm:architect > $OUTPUT_DIR/architect.log 2>&1\""

# 在新终端2：产品设计师
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/skillsets && echo '任务：设计内容日历界面' && claude code /pm:designer > $OUTPUT_DIR/designer.log 2>&1\""

# 在新终端3：原型工程师
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/skillsets && echo '任务：开发内容日历原型' && claude code /pm:developer > $OUTPUT_DIR/developer.log 2>&1\""
```

**结果：**
- 3 个新终端窗口自动打开
- 每个窗口显示对应角色的工作进度
- 产品经理在主终端监控整体进度
- 全部完成后汇总结果

---

### 场景 2：多模块并行开发

**需求：**同时开发"笔记编辑器"、"图片上传"、"标签管理"三个模块

**并行方式：**
```
原型工程师-1（笔记编辑器）
原型工程师-2（图片上传）    } 同时进行
原型工程师-3（标签管理）
```

**启动命令：**
```bash
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
OUTPUT_DIR="/tmp/pm-tasks/$TIMESTAMP"
mkdir -p $OUTPUT_DIR

# 模块1：笔记编辑器
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/lnct-web && echo '模块：笔记编辑器' && claude code /pm:developer --args 'module:note-editor' > $OUTPUT_DIR/note-editor.log 2>&1\""

# 模块2：图片上传
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/lnct-web && echo '模块：图片上传' && claude code /pm:developer --args 'module:image-upload' > $OUTPUT_DIR/image-upload.log 2>&1\""

# 模块3：标签管理
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/lnct-web && echo '模块：标签管理' && claude code /pm:developer --args 'module:tag-manager' > $OUTPUT_DIR/tag-manager.log 2>&1\""
```

---

## 实时监控

### 方法 1：查看日志文件

```bash
# 查看所有任务的输出目录
ls -la /tmp/pm-tasks/

# 查看特定任务的最新输出
OUTPUT_DIR="/tmp/pm-tasks/20260211-143000"

# 实时查看需求架构师进度
tail -f $OUTPUT_DIR/architect.log

# 实时查看产品设计师进度
tail -f $OUTPUT_DIR/designer.log

# 实时查看原型工程师进度
tail -f $OUTPUT_DIR/developer.log
```

### 方法 2：使用 tmux 分屏查看

```bash
# 创建 tmux 会话
tmux new-session -s pm-monitor

# 分屏显示 3 个日志
tmux split-window -h
tmux split-window -v
tmux select-pane -t 0
tmux split-window -v

# 在各个窗格中查看日志
tmux send-keys -t 0 "tail -f $OUTPUT_DIR/architect.log" C-m
tmux send-keys -t 1 "tail -f $OUTPUT_DIR/designer.log" C-m
tmux send-keys -t 2 "tail -f $OUTPUT_DIR/developer.log" C-m
tmux send-keys -t 3 "ls -la /tmp/pm-tasks/" C-m
```

---

## 结果汇总

### 自动汇总脚本

创建 `/Users/kakarrot/Developer/skillsets/scripts/pm-collect-results.sh`：

```bash
#!/bin/bash

# 结果汇总脚本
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

echo "📊 PM Skill 并行任务汇总"
echo "========================================"
echo ""

# 检查各个任务的状态
for role in architect designer developer; do
  LOG_FILE="$OUTPUT_DIR/${role}.log"

  if [ -f "$LOG_FILE" ]; then
    echo "✅ ${role} 任务完成"
    echo "📄 日志文件: $LOG_FILE"

    # 提取 JSON 输出（如果有）
    JSON_OUTPUT=$(grep -A 20 '"document_path"' "$LOG_FILE" | grep -B 20 '}')
    if [ ! -z "$JSON_OUTPUT" ]; then
      echo "📋 输出内容:"
      echo "$JSON_OUTPUT" | jq '.'
    fi
    echo ""
  else
    echo "⏳ ${role} 任务进行中..."
    echo ""
  fi
done

echo "========================================"
echo "📁 完整输出目录: $OUTPUT_DIR"
```

### 使用汇总脚本

```bash
# 赋予执行权限
chmod +x /Users/kakarrot/Developer/skillsets/scripts/pm-collect-results.sh

# 执行汇总
/Users/kakarrot/Developer/skillsets/scripts/pm-collect-results.sh /tmp/pm-tasks/20260211-143000
```

---

## 最佳实践

### 1. 任务拆分原则

**适合并行：**
- ✅ 独立模块开发
- ✅ 竞品调研 + 需求分析
- ✅ 前端设计 + 后端开发
- ✅ 多个页面/组件的开发

**不适合并行：**
- ❌ 有明确前后依赖的任务
- ❌ 需要频繁沟通确认的任务
- ❌ 输出作为输入的流水线任务

### 2. 沟通机制

**并行模式下的沟通：**
- 各角色在独立终端中工作
- 产品经理在主终端协调
- 使用共享文档（Docs/）传递信息
- 完成后统一验收和调整

### 3. 输出组织

**标准输出格式：**
```
/tmp/pm-tasks/
└── {timestamp}/
    ├── architect.log      # 需求架构师输出
    ├── designer.log       # 产品设计师输出
    ├── developer.log      # 原型工程师输出
    └── summary.md         # 汇总报告（手动创建）
```

### 4. 错误处理

**如果某个子任务失败：**
1. 在对应的终端窗口查看错误信息
2. 手动介入修正
3. 重新启动失败的子任务
4. 继续执行其他任务

**重新启动单个子任务：**
```bash
# 只重启需求架构师
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/skillsets && claude code /pm:architect > /tmp/pm-tasks/20260211-143000/architect-retry.log 2>&1\""
```

---

## 性能对比

### 大型项目开发（完整流程）

| 指标 | 串行模式 | 并行模式 | 提升 |
|-----|---------|---------|------|
| 需求分析 | 20分钟 | 20分钟 | - |
| 界面设计 | 20分钟 | ∥ 同时 | -20分钟 |
| 原型开发 | 30分钟 | ∥ 同时 | -30分钟 |
| 汇总整合 | - | 5分钟 | +5分钟 |
| **总计** | **70分钟** | **25分钟** | **节省 64%** |

### 多模块开发（3个独立模块）

| 指标 | 串行模式 | 并行模式 | 提升 |
|-----|---------|---------|------|
| 模块1 | 30分钟 | 30分钟 | - |
| 模块2 | 30分钟 | ∥ 同时 | -30分钟 |
| 模块3 | 30分钟 | ∥ 同时 | -30分钟 |
| **总计** | **90分钟** | **30分钟** | **节省 67%** |

---

## 注意事项

### ⚠️ 资源消耗

并行模式会同时开启多个 Claude Code 会话：
- **CPU**：多个会话同时运行
- **内存**：每个会话约 500MB - 1GB
- **API 调用**：并发调用 Claude API

**建议：**
- 确保机器有足够资源（推荐 16GB+ 内存）
- 不要并行超过 3-4 个任务
- 监控系统资源使用情况

### 💡 使用建议

1. **首次使用**：先用小任务测试并行模式
2. **逐步扩展**：从 2 个并行任务开始，逐步增加
3. **灵活切换**：根据任务特点选择串行或并行
4. **及时监控**：使用日志监控各任务进度
5. **定期汇总**：不要等所有任务完成才查看结果

---

## 快速参考

### 启动并行任务

```bash
# 产品经理会话中
/pm
# 选择并行模式

# 或手动启动
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/skillsets && claude code /pm:architect\""
```

### 监控进度

```bash
# 查看所有任务
ls -la /tmp/pm-tasks/

# 实时查看特定任务
tail -f /tmp/pm-tasks/{timestamp}/architect.log
```

### 汇总结果

```bash
# 使用汇总脚本
/Users/kakarrot/Developer/skillsets/scripts/pm-collect-results.sh /tmp/pm-tasks/{timestamp}
```

---

**提示：** 并行模式适合明确需求、独立任务、大型项目。如果需要频繁沟通确认，建议使用串行模式。
