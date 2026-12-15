#!/usr/bin/env bash
set -euo pipefail

# link-skills.sh - 创建符号链接到 ~/.claude/skills

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SKILLS_DIR="${REPO_ROOT}/skills"
CLAUDE_SKILLS_DIR="${HOME}/.claude/skills"

log() { echo -e "\033[36m[link]\033[0m $*"; }
err() { echo -e "\033[31m[error]\033[0m $*" >&2; exit 1; }

# 检查 skills 目录是否存在
[[ ! -d "${SKILLS_DIR}" ]] && err "Skills directory not found: ${SKILLS_DIR}"

# 创建 ~/.claude/skills 目录
mkdir -p "${CLAUDE_SKILLS_DIR}"

log "Linking skills from ${SKILLS_DIR} to ${CLAUDE_SKILLS_DIR}"

# 遍历 skills 目录下的所有子目录
conflicts=0
for skill_path in "${SKILLS_DIR}"/*; do
    # 跳过非目录文件
    [[ ! -d "${skill_path}" ]] && continue

    skill_name=$(basename "${skill_path}")
    target_link="${CLAUDE_SKILLS_DIR}/${skill_name}"

    # 如果符号链接已存在且指向正确位置，跳过
    if [[ -L "${target_link}" && "${target_link}" -ef "${skill_path}" ]]; then
        log "  ✓ ${skill_name} already linked correctly"
        continue
    fi

    # 保留用户文件和失效链接，继续安装其余项
    if [[ -e "${target_link}" ]] || [[ -L "${target_link}" ]]; then
        printf '[link] Conflict, kept existing path: %s\n' "${target_link}" >&2
        conflicts=$((conflicts + 1))
        continue
    fi

    # 创建符号链接
    ln -s "${skill_path}" "${CLAUDE_SKILLS_DIR}/"
    log "  ✓ ${skill_name} linked"
done

if (( conflicts > 0 )); then
    err "Skipped ${conflicts} conflicting path(s). Review the paths above and rerun make link."
fi

log "🎉 All skills linked successfully!"
