.PHONY: help link validate new test clean

SHELL := /bin/bash
SKILLS_DIR := $(shell pwd)/skills

help: ## 显示帮助信息
	@echo "Skillsets - Claude Code Skills 管理"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

link: ## 创建符号链接到 ~/.claude/skills
	@./scripts/link-skills.sh

validate: ## 校验所有 skills 格式
	@echo "🔍 Validating all skills..."
	@errors=0; \
	for skill in "$(SKILLS_DIR)"/*/; do \
		[[ "$$skill" == "$(SKILLS_DIR)/_shared/" ]] && continue; \
		./scripts/validate-skill.sh "$$skill" || errors=$$((errors + 1)); \
	done; \
	if [ $$errors -eq 0 ]; then \
		echo "✅ All skills validated successfully!"; \
	else \
		echo "❌ $$errors skill(s) failed validation"; \
		exit 1; \
	fi

new: ## 交互式创建新 skill
	@./scripts/new-skill.sh

test: validate ## 运行测试（当前只做格式校验）
	@echo "✅ Tests passed!"

clean: ## 清理临时文件
	@find . -name "*.tmp" -delete
	@find . -name "*.bak" -delete
	@find . -name ".DS_Store" -delete
	@echo "🧹 Cleaned up temporary files"
