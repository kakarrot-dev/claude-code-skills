#!/bin/bash
# 抖音视频批量下载辅助脚本
# 用于组织和管理视频下载流程

echo "============================================================"
echo "📥 抖音视频批量下载助手"
echo "============================================================"
echo ""
echo "作者: 刺猬星球super-i"
echo "目标目录: downloads/刺猬星球super-i/"
echo ""
echo "============================================================"
echo "📋 使用步骤："
echo "============================================================"
echo ""
echo "1️⃣  收集视频链接"
echo "   - 打开抖音 App"
echo "   - 进入作者主页浏览视频"
echo "   - 每个想下载的视频点击'分享' → '复制链接'"
echo "   - 粘贴链接到 video_links.txt（每行一个）"
echo ""
echo "2️⃣  下载视频"
echo "   方式 A: 抖音 App 直接保存（推荐）"
echo "          - 点击视频 → 分享 → 保存本地"
echo "          - 从手机传输到电脑"
echo ""
echo "   方式 B: 在线工具下载"
echo "          - 访问 https://snaptik.app/"
echo "          - 逐个粘贴链接下载"
echo ""
echo "3️⃣  整理视频到目录"
echo "   - 将下载的视频移动到: downloads/刺猬星球super-i/"
echo ""
echo "4️⃣  批量分析"
echo "   - 运行: python3 batch_analyze.py ./downloads/刺猬星球super-i/ \"刺猬星球super-i\""
echo ""
echo "============================================================"
echo "📊 当前状态检查"
echo "============================================================"
echo ""

# 检查目录
if [ -d "downloads/刺猬星球super-i" ]; then
    video_count=$(find downloads/刺猬星球super-i -name "*.mp4" -o -name "*.MP4" | wc -l | tr -d ' ')
    echo "✅ 目录已存在"
    echo "📹 当前视频数量: $video_count 个"

    if [ $video_count -gt 0 ]; then
        echo ""
        echo "🎬 视频列表:"
        find downloads/刺猬星球super-i -name "*.mp4" -o -name "*.MP4" | while read file; do
            echo "   - $(basename "$file")"
        done
        echo ""
        echo "💡 可以开始批量分析了！"
        echo "   运行: python3 batch_analyze.py ./downloads/刺猬星球super-i/ \"刺猬星球super-i\""
    else
        echo "⚠️  目录为空，请先下载视频"
    fi
else
    echo "📁 创建目录: downloads/刺猬星球super-i/"
    mkdir -p downloads/刺猬星球super-i
    echo "✅ 目录已创建"
fi

echo ""
echo "============================================================"
echo "📝 链接收集文件"
echo "============================================================"
echo ""

if [ -f "video_links.txt" ]; then
    link_count=$(wc -l < video_links.txt | tr -d ' ')
    echo "✅ video_links.txt 已存在"
    echo "🔗 链接数量: $link_count 个"
    echo ""
    echo "📋 链接预览:"
    head -5 video_links.txt | while read link; do
        echo "   - $link"
    done
    if [ $link_count -gt 5 ]; then
        echo "   ..."
    fi
else
    echo "📝 创建 video_links.txt"
    touch video_links.txt
    echo "# 将抖音视频链接粘贴到这里，每行一个链接" > video_links.txt
    echo "# 示例:" >> video_links.txt
    echo "# https://v.douyin.com/xxxxx/" >> video_links.txt
    echo "# https://v.douyin.com/yyyyy/" >> video_links.txt
    echo ""
    echo "✅ 已创建 video_links.txt"
    echo "💡 请编辑此文件，每行添加一个视频链接"
fi

echo ""
echo "============================================================"
