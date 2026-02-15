#!/usr/bin/env bash
set -euo pipefail

# new-skill.sh - 交互式创建新 skill

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SKILLS_DIR="${REPO_ROOT}/skills"

log() { echo -e "\033[32m[new]\033[0m $*"; }
err() { echo -e "\033[31m[error]\033[0m $*" >&2; exit 1; }

echo "🆕 Create New Skill"
echo ""

# 询问 skill 名称
read -p "Skill name (lowercase-with-dashes): " skill_name

# 验证名称格式
if [[ ! "${skill_name}" =~ ^[a-z0-9-]+$ ]]; then
    err "Invalid skill name. Use lowercase letters, numbers, and dashes only."
fi

SKILL_PATH="${SKILLS_DIR}/${skill_name}"

# 检查是否已存在
if [[ -d "${SKILL_PATH}" ]]; then
    err "Skill '${skill_name}' already exists at ${SKILL_PATH}"
fi

# 询问描述
read -p "Short description: " description

# 创建目录
mkdir -p "${SKILL_PATH}"
log "Created directory: ${SKILL_PATH}"

# 创建 skill.json
cat > "${SKILL_PATH}/skill.json" << JSON
{
  "name": "${skill_name}",
  "description": "${description}"
}
JSON

log "Created skill.json"

# 创建 SKILL.md
cat > "${SKILL_PATH}/SKILL.md" << 'MARKDOWN'
# ${skill_name}

## 概述

[简要说明这个 skill 的目的和职责]

## 启动流程

当用户调用 `/${skill_name}` 时：

1. [第一步做什么]
2. [第二步做什么]

## 工作流程

### 步骤 1: [步骤名称]

[详细描述]

### 步骤 2: [步骤名称]

[详细描述]

## 输入输出

**输入：**
- [期望的输入格式]

**输出：**
- [期望的输出格式]

## 示例

```
用户: /${skill_name}
助手: [示例响应]
```

## 注意事项

- [特殊规则]
- [限制条件]
- [错误处理]
MARKDOWN

log "Created SKILL.md"

# 显示下一步
echo ""
log "🎉 Skill '${skill_name}' created successfully!"
echo ""
echo "Next steps:"
echo "  1. Edit ${SKILL_PATH}/SKILL.md to define the skill behavior"
echo "  2. Run: ./scripts/validate-skill.sh ${SKILL_PATH}"
echo "  3. Test the skill in Claude Code: /${skill_name}"
echo "  4. Commit: git add ${SKILL_PATH} && git commit -m 'feat: add ${skill_name} skill'"
