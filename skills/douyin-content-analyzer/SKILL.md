---
name: douyin-content-analyzer
description: Use when user requests analyzing Douyin/TikTok video files - transcribes audio, detects topic, generates structured markdown knowledge entries, and saves to unified OneDrive knowledge base
---

# Douyin Content Analyzer

## Overview

Automated tool for analyzing Douyin (Chinese TikTok) video files: extracts audio, transcribes to text using Whisper, automatically detects topic classification, and generates structured knowledge entries saved to OneDrive unified knowledge base. Fully local processing, zero external API cost.

## When to Use

**Use this skill when:**
- User wants to analyze local Douyin/TikTok video files
- Need audio transcription from Chinese videos
- Want AI-generated markdown summaries saved to knowledge base
- Building a unified knowledge library from video content
- Prefer local processing with OneDrive cloud sync

**Don't use for:**
- Text-only content analysis (use direct text processing)
- Live streaming analysis (this is for saved video files)
- Downloading videos from URLs (use manual download methods instead)

## Quick Reference

| Task | Command | Output |
|------|---------|--------|
| **单视频分析（推荐）** | `python3 simple_analyze.py <video> [author]` | 转录 → 主题识别 → 知识库条目 → 索引更新 |
| 批量分析目录 | `python3 batch_analyze.py <目录> [作者名]` | 批量处理目录下所有视频 |
| 测试主题识别 | `python3 topic_detector.py <text>` | 显示识别的主题分类 |
| 更新索引 | `python3 index_updater.py` | 重新扫描并更新 index.md |
| 检查依赖 | `./setup.sh` | 安装 Whisper、ffmpeg、PyYAML |

## Implementation

### Workflow

```
本地视频 → 提取音频 (ffmpeg) → 转录 (Whisper) →
主题识别 (keyword matching) → 生成知识条目 (structured markdown) →
保存到 OneDrive 知识库 (topic-based folders) → 更新索引 (index.md)
```

**Key Features:**
- ✅ Fully automated pipeline
- ✅ Topic auto-detection (AI绘画, AI视频生成, 提示词工程, ComfyUI, 编程, 其他)
- ✅ OneDrive unified knowledge base (multi-skill shared)
- ✅ Smart index updating (preserves other skill entries)
- ✅ Zero external API cost
- ✅ Cloud sync across devices

### Quick Start

```bash
# 1. Install dependencies
./setup.sh
brew install ffmpeg  # macOS

# 2. Configure knowledge base path (optional, default already set)
# Edit config.yaml if OneDrive path is different

# 3. Analyze single video
python3 simple_analyze.py "/path/to/video.mp4"

# 4. With author name (recommended)
python3 simple_analyze.py "/path/to/video.mp4" "作者名"

# 5. Batch analyze directory
python3 batch_analyze.py ./videos/ "作者名"
```

**How to get videos:**
1. 抖音 App → 分享 → 保存本地 → 传输到电脑
2. 在线工具：https://snaptik.app/ 或 https://douyin.wtf/

**Output:**
- Knowledge entry: `OneDrive/知识库/{topic}/dy-{video_id}-{title}.md`
- Unified index: `OneDrive/知识库/index.md`
- Local transcript (optional): `./douyin_analysis/{video}-转录.txt`

### Configuration

Edit `config.yaml` to customize:

```yaml
# OneDrive knowledge base path
knowledge_base:
  root_path: "/Users/kakarrot/Library/CloudStorage/OneDrive-个人/知识库"

# Whisper model (base=fast, small=balanced, medium=accurate)
whisper:
  model: "base"
  language: "zh"

# Topic detection keywords
topic_detection:
  keywords:
    AI绘画: ["Stable Diffusion", "Flux", "Midjourney", ...]
    AI视频生成: ["Sora", "Runway", ...]
    # ... customize per your needs

# Output options
output:
  keep_local_transcript: true
  show_transcript: true
```

### Knowledge Entry Template

Generated markdown follows unified template:

```markdown
# {Video Title}

## 基本信息
- 来源：抖音视频（本地分析）
- 作者：{author}
- 视频ID：{hash}
- 主题分类：{AI绘画/AI视频生成/etc}
- 添加日期：{YYYY-MM-DD HH:MM}

## 内容概述
（待 Claude Code 分析生成）

## 核心知识点
（待 Claude Code 提取）

## 提示词与参数记录
（如适用）

## 实用技巧总结
（待 Claude Code 总结）

## 原始转录文本
<details>
<summary>展开查看完整语音转文字内容</summary>
{full transcript}
</details>

---
*本文档由 Claude Code douyin-content-analyzer 自动生成*
```

### Index Management

The tool automatically updates `OneDrive/知识库/index.md` with:
- Topic-based classification
- Source-based classification (douyin, books, courses, etc.)
- Recent updates timeline
- Smart merging (preserves entries from other skills)

**Example index structure:**

```markdown
# 统一知识库索引

## 📚 按主题分类

### AI绘画
| 序号 | 标题 | 来源 | 添加日期 |
|------|------|------|----------|
| 1 | [Flux提示词技巧](./AI绘画/dy-abc123-flux提示词.md) | 抖音-AI绘画老王 | 2026-02-13 |
...

## 📝 最近更新
（最新10条，跨所有主题和来源）

## 🔍 按来源分类
### 抖音视频
- 总计：15 个条目
...
```

## Common Mistakes

### ❌ Config file not found

**Problem:** `FileNotFoundError: config.yaml`

**Fix:**
```bash
# Ensure you're in the skill directory
cd /Users/kakarrot/Developer/skillsets/skills/douyin-content-analyzer/
python3 simple_analyze.py ./video.mp4
```

### ❌ ffmpeg Not Found

**Problem:** `ffmpeg: command not found`

**Fix:**
```bash
# macOS
brew install ffmpeg

# Linux (Ubuntu/Debian)
sudo apt install ffmpeg
```

### ❌ Whisper Recognition Inaccurate

**Problem:** Poor Chinese transcription quality

**Fix:** Use larger model in `config.yaml`:
```yaml
whisper:
  model: "small"  # or "medium" for higher accuracy
```

| Model | Speed | Accuracy | Memory |
|-------|-------|----------|--------|
| base  | Fastest | Medium | ~1.5GB |
| small | Medium | High | ~2GB |
| medium | Slow | Very High | ~5GB |

**Recommended:** `small` for balanced speed/accuracy

### ❌ OneDrive Path Not Found

**Problem:** `OneDrive path does not exist`

**Fix:** Update path in `config.yaml`:
```yaml
knowledge_base:
  root_path: "/Users/{your-username}/Library/CloudStorage/OneDrive-个人/知识库"
```

Or create the directory:
```bash
mkdir -p ~/Library/CloudStorage/OneDrive-个人/知识库
```

### ❌ Topic Detection Always Returns "其他"

**Problem:** All videos classified as "其他" (Other)

**Fix:** Check transcript content and customize keywords in `config.yaml`:
```yaml
topic_detection:
  keywords:
    AI绘画:
      - "您的关键词"
      - "视频中常出现的词"
  threshold: 1  # Lower if needed
```

## Performance Notes

**Processing time per video (with 'base' model):**
- Audio extraction: ~5s
- Transcription: ~30s-2min (depends on video length)
- Topic detection: <1s
- Knowledge entry generation: ~1s
- Index update: ~2s

**Total:** ~1-3 minutes per video

**Tips:**
- Use 'base' model for speed, 'small' for accuracy
- Process multiple videos sequentially (supports batch in future)
- OneDrive syncs automatically in background

## Usage Examples

### Example 1: 单视频分析

```bash
cd /Users/kakarrot/Developer/skillsets/skills/douyin-content-analyzer/

# Basic usage
python3 simple_analyze.py "/path/to/video.mp4"

# With author name (recommended)
python3 simple_analyze.py "/path/to/video.mp4" "刺猬星球super-i"
```

**Output:**
```
============================================================
🎬 处理视频: video.mp4
============================================================
   🎙️  提取音频: video.mp4
   🤖 使用 Whisper 转录音频（模型: base）...
   ✅ 转录完成，文本长度: 1234 字符

   🔍 识别视频主题...
   🏷️  主题识别结果: AI绘画
   📊 各主题匹配度：
      ✓ AI绘画: 5 个关键词
        AI视频生成: 1 个关键词

   📝 生成知识库条目...
   ✅ 知识条目已保存: OneDrive/知识库/AI绘画/dy-abc123-video.md

   📊 更新知识库索引...
   ✓ 发现 16 个条目
   ✅ 索引已更新: OneDrive/知识库/index.md

============================================================
✅ 处理完成！
============================================================
📄 知识条目: OneDrive/知识库/AI绘画/dy-abc123-video.md
🏷️  主题分类: AI绘画
💡 下一步：可以用 Claude Code 进一步完善知识条目内容
============================================================
```

### Example 2: 批量处理

```bash
# Batch analyze all videos in directory
python3 batch_analyze.py ./downloads/刺猬星球super-i/ "刺猬星球super-i"
```

### Example 3: 测试主题识别

```bash
# Process multiple videos
for video in /path/to/videos/*.mp4; do
    echo "Processing: $video"
    python3 simple_analyze.py "$video"
done
```

### Example 3: 测试主题识别

```bash
# Test topic detection
python3 topic_detector.py "今天教大家用 Flux 模型生成图片，提示词是..."

# Output:
# 测试文本: 今天教大家用 Flux 模型生成图片...
#    🏷️  主题识别结果: AI绘画
#    📊 各主题匹配度：
#       ✓ AI绘画: 3 个关键词
```

### Example 4: Further Enhancement with Claude Code

After generating knowledge entry, use Claude Code to enhance:

```
"请读取 ~/Library/CloudStorage/OneDrive-个人/知识库/AI绘画/dy-abc123-video.md
分析转录内容并完善：
1. 内容概述（2-3句话）
2. 提取核心知识点（3-5个）
3. 总结实用技巧
4. 如果有提示词，完整记录"
```

Claude Code will intelligently fill in the template sections.

## Real-World Impact

**Before:**
- Video content scattered, hard to reference
- Manual note-taking time-consuming
- Knowledge fragmented across sources

**After:**
- Unified OneDrive knowledge base
- Auto-categorized by topic
- Searchable (Spotlight, OneDrive search)
- Synced across devices
- Structured for AI consumption
- Shareable with other skills

**Use Cases:**
- Building AI prompt library from tutorial videos
- Learning technical skills (coding, design, etc.)
- Organizing educational content
- Creating personal knowledge base

## Architecture

```
simple_analyze.py (main orchestrator)
    ↓
├── topic_detector.py (keyword-based classification)
├── knowledge_generator.py (markdown template)
└── index_updater.py (smart index merging)
    ↓
OneDrive/知识库/
  ├── AI绘画/
  ├── AI视频生成/
  ├── ComfyUI/
  ├── 编程/
  ├── 提示词工程/
  ├── 其他/
  └── index.md (unified index)
```

## Dependencies

- Python 3.8+
- openai-whisper
- ffmpeg
- PyYAML
- pathlib, hashlib, re (built-in)

**Install:**
```bash
./setup.sh
brew install ffmpeg  # macOS
```
