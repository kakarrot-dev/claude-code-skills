#!/bin/bash
# 抖音视频智能分析器 v2.0 - 环境配置脚本

echo "🚀 开始配置抖音视频智能分析器 v2.0..."
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python3，请先安装 Python"
    exit 1
fi

echo "✅ Python 版本: $(python3 --version)"

# 安装 Python 依赖
echo ""
echo "📦 安装 Python 依赖..."

pip3 install --upgrade pip

# 从 requirements.txt 安装
if [ -f "requirements.txt" ]; then
    pip3 install -r requirements.txt
else
    # 手动安装核心依赖
    pip3 install openai-whisper    # 语音识别
    pip3 install PyYAML            # 配置文件解析

    # 尝试安装 opencc（简繁转换）
    echo ""
    echo "📥 安装 opencc（简繁转换）..."
    pip3 install opencc-python-reimplemented || pip3 install opencc || echo "⚠️  opencc 安装失败（可选依赖，将使用内置转换表）"
fi

echo ""
echo "✅ Python 依赖安装完成"

# 检查 ffmpeg
echo ""
if ! command -v ffmpeg &> /dev/null; then
    echo "📥 需要安装 ffmpeg（音频处理工具）"
    echo ""
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "在 macOS 上，运行:"
        echo "  brew install ffmpeg"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "在 Linux 上，运行:"
        echo "  sudo apt install ffmpeg  # Debian/Ubuntu"
        echo "  sudo yum install ffmpeg  # CentOS/RHEL"
    fi
    echo ""
    echo "⚠️  请安装 ffmpeg 后再继续"
else
    echo "✅ ffmpeg 已安装: $(ffmpeg -version | head -1)"
fi

# 检查配置文件
echo ""
if [ ! -f "config.yaml" ]; then
    echo "⚠️  config.yaml 不存在，请确保配置文件存在"
    echo "   如果是首次安装，config.yaml 应该已经在代码库中"
else
    echo "✅ config.yaml 已存在"
fi

# 添加执行权限
chmod +x *.py 2>/dev/null

echo ""
echo "=" * 60
echo "✅ 配置完成！"
echo "=" * 60
echo ""
echo "📋 新功能 v2.0:"
echo "  ✅ Whisper medium 模型（高精度转录）"
echo "  ✅ 自动简繁转换"
echo "  ✅ 智能标点恢复"
echo "  ✅ AI 内容分析"
echo "  ✅ Obsidian 优化格式"
echo ""
echo "📋 下一步:"
echo "1. 检查 config.yaml 配置（特别是 OneDrive 路径）"
echo "2. 运行单视频分析:"
echo "   python3 smart_analyze.py <视频文件路径> [作者名]"
echo ""
echo "3. 或运行批量分析:"
echo "   python3 batch_smart_analyze.py <视频目录> [作者名]"
echo ""
echo "💡 示例："
echo "   python3 smart_analyze.py ./video.mp4 \"刺猬星球super-i\""
echo "   python3 batch_smart_analyze.py ~/Downloads \"刺猬星球super-i\""
echo ""
