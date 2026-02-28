#!/bin/bash
# Demo Doc Generator - 环境安装脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS_DIR="$SCRIPT_DIR/capture/scripts"

echo "=== Demo Doc Generator 环境安装 ==="

# 检查 Python3
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3，请先安装 Python 3.8+"
    exit 1
fi

echo "Python: $(python3 --version)"

# 安装依赖
echo "正在安装 Playwright..."
pip3 install -r "$SCRIPTS_DIR/requirements.txt"

# 安装浏览器
echo "正在安装 Chromium 浏览器..."
python3 -m playwright install chromium

echo ""
echo "=== 安装完成! ==="
echo "使用方式: 在 Claude Code 中调用 /demo-doc-generator"
