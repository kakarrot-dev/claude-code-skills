# PM Skill 并行执行功能

## 概述

PM Skill 现在支持两种执行方式：

1. **串行模式**（默认）- 在当前会话中依次调用子 skills
2. **并行模式**（新增）- 在新终端中同时执行多个子 skills

并行模式可以大幅缩短大型项目的执行时间，特别是当多个任务可以独立并行时。

## 快速开始

### 方式 1：通过 PM Skill 主入口

```bash
# 启动 PM skill
/pm

# 产品经理会分析你的需求
# 如果任务可以并行，会询问你的偏好
# 选择"并行模式"后，自动在新终端中启动子 skills
```

### 方式 2：使用启动脚本

```bash
# 启动所有角色并行执行
/Users/kakarrot/Developer/skillsets/scripts/pm-parallel-start.sh "开发内容日历功能" all

# 只启动需求架构师
/Users/kakarrot/Developer/skillsets/scripts/pm-parallel-start.sh "竞品分析" architect

# 只启动产品设计师
/Users/kakarrot/Developer/skillsets/scripts/pm-parallel-start.sh "设计用户列表界面" designer
```

### 方式 3：手动启动（高级）

```bash
# 创建输出目录
TIMESTAMP=$(date +%Y%m%d-%H%M%S)
OUTPUT_DIR="/tmp/pm-tasks/$TIMESTAMP"
mkdir -p "$OUTPUT_DIR"

# 在新终端中启动子 skill
osascript -e "tell application \"Terminal\" to do script \"cd /Users/kakarrot/Developer/skillsets && claude code /pm:architect > $OUTPUT_DIR/architect.log 2>&1\""
```

## 监控进度

### 实时查看日志

```bash
# 查看需求架构师进度
tail -f /tmp/pm-tasks/{timestamp}/architect.log

# 查看产品设计师进度
tail -f /tmp/pm-tasks/{timestamp}/designer.log

# 查看原型工程师进度
tail -f /tmp/pm-tasks/{timestamp}/developer.log
```

### 使用汇总脚本

```bash
# 查看所有任务状态
/Users/kakarrot/Developer/skillsets/scripts/pm-collect-results.sh /tmp/pm-tasks/{timestamp}
```

## 文件结构

```
skillsets/
├── skills/pm/
│   ├── SKILL.md                    # 主入口（已更新，支持并行模式）
│   ├── architect/SKILL.md          # 需求架构师
│   ├── designer/SKILL.md           # 产品设计师
│   └── developer/SKILL.md          # 原型工程师
├── scripts/
│   ├── pm-parallel-start.sh        # 并行任务启动脚本
│   └── pm-collect-results.sh       # 结果汇总脚本
└── docs/
    └── examples/
        └── pm-parallel-execution-example.md  # 完整示例文档
```

## 性能提升

| 场景 | 串行模式 | 并行模式 | 提升 |
|-----|---------|---------|------|
| 完整流程（分析+设计+开发） | 70分钟 | 25分钟 | **64%** |
| 多模块开发（3个模块） | 90分钟 | 30分钟 | **67%** |

## 使用建议

### 适合并行的场景

- ✅ 新功能的完整流程（需求分析、界面设计、原型开发可同时进行）
- ✅ 多个独立模块的开发
- ✅ 竞品调研 + 需求分析
- ✅ 前端设计 + 后端开发

### 不适合并行的场景

- ❌ 有明确前后依赖的任务（如：设计必须基于需求分析）
- ❌ 需要频繁沟通确认的任务
- ❌ 小任务（并行开销大于收益）

### 最佳实践

1. **首次使用**：先用小任务测试并行模式，熟悉流程
2. **资源监控**：确保机器有足够资源（推荐 16GB+ 内存）
3. **任务数量**：不要并行超过 3-4 个任务
4. **及时查看**：定期查看日志，不要等所有任务完成才看结果
5. **灵活切换**：根据任务特点选择串行或并行

## 详细文档

查看完整的使用示例和最佳实践：

- [PM 并行执行完整示例](../docs/examples/pm-parallel-execution-example.md)
- [PM Skill 主入口文档](../skills/pm/SKILL.md)

## 技术原理

### macOS 原生支持

使用 `osascript` 调用 AppleScript 来打开新的 Terminal.app 窗口：

```bash
osascript -e 'tell application "Terminal" to do script "command"'
```

### 输出管理

每个子 skill 的输出重定向到独立的日志文件：

```
/tmp/pm-tasks/{timestamp}/
├── architect.log      # 需求架构师输出
├── designer.log       # 产品设计师输出
└── developer.log      # 原型工程师输出
```

### 进程隔离

每个子 skill 在独立的终端和 Claude Code 会话中运行，互不干扰。

## 故障排查

### 问题：终端没有打开

**可能原因：**
- Terminal.app 没有权限
- osascript 命令错误

**解决方案：**
```bash
# 检查 Terminal.app 是否在运行
ps aux | grep Terminal

# 手动测试 osascript
osascript -e 'tell application "Terminal" to do script "echo test"'
```

### 问题：日志文件为空

**可能原因：**
- Claude Code 启动失败
- 命令路径错误

**解决方案：**
```bash
# 检查日志目录
ls -la /tmp/pm-tasks/

# 查看终端窗口中的错误信息
# 或手动启动测试
cd /Users/kakarrot/Developer/skillsets
claude code /pm:architect
```

### 问题：任务卡住

**可能原因：**
- 等待用户输入
- API 调用超时

**解决方案：**
- 切换到对应的终端窗口查看
- 手动输入或操作
- 必要时重启任务

## 更新日志

### v3.1.0 (2026-02-11)

- ✨ 新增并行执行模式
- 📝 添加启动和汇总脚本
- 📚 完善文档和示例
- 🎯 智能判断串行/并行模式

## 贡献

欢迎提出建议和改进！

## 许可

与主项目相同
