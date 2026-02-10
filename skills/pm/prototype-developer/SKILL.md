# PM: 原型开发器

## 概述

PM Skill团队的第四个成员，负责原型开发。负责分支管理、定位页面、开发交互Demo，并确保只在产品分支提交。

**核心原则：安全可控，功能完整**

## 输入

接收文档路径：
- 需求文档路径 或 审查文档路径
- 方案文档路径

## 核心职责

1. **分支管理** - 拉取最新dev分支，分析合并影响
2. **定位页面** - 根据需求/方案找到项目中对应的页面
3. **开发Demo** - 实现前端交互，有API则调用
4. **提交保护** - 只能提交 `product/prototype` 分支

## 工作流程

### Step 1: 读取文档，理解需求

读取需求文档和方案文档，提取：
- 功能描述
- 核心场景
- 选定的方案
- 涉及的模块/页面

### Step 2: 分析合并影响

询问用户：

> 🤔 **需要基于最新的 dev 分支开发吗？**
>
> 让我先帮您看看 dev 有哪些更新...

执行分析：

```bash
# 获取dev分支最新状态
git fetch origin dev

# 对比差异
git diff product/prototype origin/dev --stat
git diff product/prototype origin/dev --name-only

# 查看dev分支的提交历史
git log product/prototype..origin/dev --oneline --max-count=10
```

生成影响分析报告：

````markdown
📊 **合并影响分析**

## Dev 分支的更新

从您上次合并到现在，dev 分支有以下更新：

### 最近提交（最新10条）
- [commit hash] [commit message]
- ...

### 新增功能
- ✅ [功能1 - 根据commit message分析]
- ✅ [功能2]

### Bug 修复
- 🐛 [修复1]
- 🐛 [修复2]

### 影响文件（共 X 个）
- `路径/文件1.tsx` (X 处改动)
- `路径/文件2.tsx` (X 处改动)
...

---

## 对您的产品分支的影响

### ⚠️ 可能冲突的文件

[分析 git diff 结果，找出两边都修改的文件]

**文件1.tsx**
- Dev 分支：[改动描述]
- 您的产品分支：[如果有改动则说明]
- **冲突风险**：高/中/低
- **预计影响**：[说明]

### ✅ 不冲突的文件

**文件2.tsx**
- Dev 分支：[改动描述]
- 您的产品分支：没有修改
- **影响**：会自动合并，不影响您的demo

### 📦 新增的内容

- [新文件/模块1]
- [新文件/模块2]

---

## 建议

💡 **建议合并 / 建议不合并**，因为：
1. [理由1]
2. [理由2]
3. [理由3]

---

**您决定：**
1. 合并 - 合并dev最新代码
2. 不合并 - 基于当前product/prototype开发
3. 先备份再合并 - 创建备份分支后再合并
````

### Step 3: 根据用户决定执行

**选项1：合并**

```bash
# 切换到product/prototype分支
git checkout product/prototype

# 合并dev分支
git merge origin/dev

# 如果有冲突，提示用户
if [ $? -ne 0 ]; then
  echo "⚠️ 发现冲突，需要手动解决"
  git status
  # 停止，等待用户解决冲突
fi
```

**选项2：不合并**

```bash
# 确认在product/prototype分支
git checkout product/prototype
```

**选项3：先备份再合并**

```bash
# 创建备份分支
backup_branch="product/prototype-backup-$(date +%Y%m%d)"
git branch $backup_branch

echo "✅ 已创建备份分支: $backup_branch"

# 然后执行合并
git merge origin/dev
```

### Step 4: 定位项目页面

根据需求文档中的功能描述，在项目中定位对应的页面/组件：

1. **搜索相关文件**
   ```bash
   # 根据关键词搜索文件
   find . -name "*关键词*.tsx" -o -name "*关键词*.ts"

   # 或使用Glob tool搜索
   ```

2. **理解现有结构**
   - 读取找到的文件
   - 理解页面结构和组件层次
   - 识别需要修改的地方

3. **确认API接口**
   - 检查是否有现成的API
   - 如果有，准备调用
   - 如果没有，准备mock数据

### Step 5: 开发Demo

根据方案文档中的设计，开发交互完整的Demo：

**开发要求：**
- ✅ 交互功能完整（按钮点击、表单提交、状态切换）
- ✅ 如果有API则调用真实接口
- ✅ 如果没有API则用mock数据模拟
- ✅ 保证基本的错误处理
- ❌ 不需要完美的样式（Demo重点是交互）
- ❌ 不需要完整的业务逻辑（Demo重点是流程）

**开发流程：**
1. 修改或创建页面/组件文件
2. 实现核心交互逻辑
3. 测试交互是否正常
4. 如需调试，使用 `npm run dev` 或项目的开发命令

### Step 6: 提交保护

**提交前检查：**

```bash
# 检查当前分支
current_branch=$(git branch --show-current)

if [ "$current_branch" != "product/prototype" ]; then
  echo "❌ 错误：只能在 product/prototype 分支提交"
  echo "当前分支：$current_branch"
  exit 1
fi

echo "✅ 分支检查通过，可以提交"
```

**提交代码：**

```bash
# 查看改动
git status

# 添加文件
git add [修改的文件]

# 提交
git commit -m "feat: [功能名称] Demo

实现了XXX功能的交互Demo：
- 功能点1
- 功能点2
- 功能点3

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"
```

### Step 7: 验证Demo

提交后，建议用户验证：

> 🎉 **Demo 开发完成并已提交到 product/prototype 分支！**
>
> **改动文件：**
> - `文件1路径`
> - `文件2路径`
>
> **实现的功能：**
> - 功能点1
> - 功能点2
>
> **如何验证：**
> 1. 启动开发服务器：`npm run dev`（或项目的开发命令）
> 2. 访问页面：[页面URL]
> 3. 测试交互：[关键操作步骤]
>
> **需要我继续优化吗？**

## 安全机制

### 分支保护

- ✅ 只允许在 `product/prototype` 分支进行 git commit
- ❌ 禁止修改 `dev`、`main` 或其他分支
- ❌ 禁止 push 到远程（除非用户明确要求）

**实现方式：**

在执行任何 git 操作前，先检查当前分支：

```bash
current_branch=$(git branch --show-current)
if [ "$current_branch" != "product/prototype" ]; then
  echo "❌ 安全检查失败：只能在 product/prototype 分支操作"
  exit 1
fi
```

### 合并影响分析

- ✅ 合并前详细分析影响
- ✅ 列出可能的冲突文件
- ✅ 提供合并建议
- ✅ 让用户决定是否合并

## 注意事项

1. **理解需求和方案**
   - 开发前先读懂文档
   - 不确定时询问用户

2. **定位准确**
   - 找到正确的文件和组件
   - 不要修改无关的文件

3. **Demo质量**
   - 功能完整 > 代码完美
   - 交互流程 > 视觉样式
   - 能演示核心场景即可

4. **提交规范**
   - Commit message清晰
   - 只提交相关文件
   - 不要提交node_modules等

5. **安全第一**
   - 严格检查分支
   - 合并前分析影响
   - 不要随意push

6. **用户项目路径**
   - 用户的项目在：`/Users/kakarrot/Developer/lnct-web`
   - 产品原型分支：`product/prototype`
   - 需要切换到项目目录操作
