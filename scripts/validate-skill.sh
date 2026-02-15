#!/usr/bin/env bash
set -euo pipefail

# validate-skill.sh - 校验单个 skill 的格式

SKILL_DIR="${1:-}"

log() { echo -e "\033[35m[validate]\033[0m $*"; }
err() { echo -e "\033[31m[error]\033[0m $*"; }
ok() { echo -e "\033[32m[ok]\033[0m $*"; }

[[ -z "${SKILL_DIR}" ]] && {
    echo "Usage: $0 <skill-directory>"
    exit 1
}

[[ ! -d "${SKILL_DIR}" ]] && {
    err "Directory not found: ${SKILL_DIR}"
    exit 1
}

SKILL_NAME=$(basename "${SKILL_DIR}")
ERRORS=0

log "Validating skill: ${SKILL_NAME}"

# 检查 skill.json 是否存在
if [[ ! -f "${SKILL_DIR}/skill.json" ]]; then
    err "  ✗ skill.json not found"
    ERRORS=$((ERRORS + 1))
else
    ok "  ✓ skill.json exists"

    # 检查 JSON 格式
    if ! jq empty "${SKILL_DIR}/skill.json" 2>/dev/null; then
        err "  ✗ skill.json is not valid JSON"
        ERRORS=$((ERRORS + 1))
    else
        ok "  ✓ skill.json is valid JSON"

        # 检查必需字段
        if ! jq -e '.name' "${SKILL_DIR}/skill.json" >/dev/null 2>&1; then
            err "  ✗ skill.json missing 'name' field"
            ERRORS=$((ERRORS + 1))
        else
            ok "  ✓ skill.json has 'name' field"
        fi

        if ! jq -e '.description' "${SKILL_DIR}/skill.json" >/dev/null 2>&1; then
            err "  ✗ skill.json missing 'description' field"
            ERRORS=$((ERRORS + 1))
        else
            ok "  ✓ skill.json has 'description' field"
        fi
    fi
fi

# 检查 SKILL.md 是否存在
if [[ ! -f "${SKILL_DIR}/SKILL.md" ]]; then
    err "  ✗ SKILL.md not found"
    ERRORS=$((ERRORS + 1))
else
    ok "  ✓ SKILL.md exists"

    # 检查文件不为空
    if [[ ! -s "${SKILL_DIR}/SKILL.md" ]]; then
        err "  ✗ SKILL.md is empty"
        ERRORS=$((ERRORS + 1))
    else
        ok "  ✓ SKILL.md is not empty"
    fi
fi

# 总结
if [[ ${ERRORS} -eq 0 ]]; then
    ok "🎉 Skill '${SKILL_NAME}' validation passed!"
    exit 0
else
    err "❌ Skill '${SKILL_NAME}' validation failed with ${ERRORS} error(s)"
    exit 1
fi
