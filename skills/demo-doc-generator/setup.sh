#!/bin/bash
# Demo Doc Generator - 环境安装脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS_DIR="$SCRIPT_DIR/capture/scripts"
VENV_DIR="$SCRIPT_DIR/.venv"

echo "=== Demo Doc Generator 环境安装 ==="

# 检查 Python3
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3，请先安装 Python 3.8+"
    exit 1
fi

echo "Python: $(python3 --version)"

# 创建虚拟环境
if [ ! -d "$VENV_DIR" ]; then
    echo "正在创建虚拟环境..."
    python3 -m venv "$VENV_DIR"
fi

# 激活虚拟环境并安装依赖
echo "正在安装 Playwright..."
"$VENV_DIR/bin/pip" install -r "$SCRIPTS_DIR/requirements.txt"

# 安装浏览器
echo "正在安装 Chromium 浏览器..."
"$VENV_DIR/bin/python" -m playwright install chromium

echo ""
echo "=== 安装完成! ==="
echo "虚拟环境: $VENV_DIR"
echo "使用方式: 在 Claude Code 中调用 /demo-doc-generator"
echo ""
echo "注意: 脚本将通过 $VENV_DIR/bin/python3 运行，无需手动激活虚拟环境"
