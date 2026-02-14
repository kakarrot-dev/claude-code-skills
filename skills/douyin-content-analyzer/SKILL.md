---
name: douyin-content-analyzer
description: Use when user requests analyzing Douyin/TikTok video files - transcribes audio using Whisper, then delegates to obsidian-knowledge-writer skill for complete knowledge document generation and OneDrive storage
---

# Douyin Content Analyzer

## Overview

Automated video transcription tool for Douyin (Chinese TikTok) videos: extracts audio and transcribes to text using Whisper, then **delegates to obsidian-knowledge-writer skill** for complete knowledge document generation and OneDrive storage.

**Core Principle:** Quality over speed - videos are processed sequentially, one at a time, with full quality analysis.

## When to Use

**Use this skill when:**
- User wants to analyze local Douyin/TikTok video files
- Need audio transcription from Chinese videos
- Want to build knowledge base from video content

**Don't use for:**
- Text-only content analysis (use direct text processing)
- Live streaming analysis (this is for saved video files)
- Downloading videos from URLs (use manual download methods instead)

## Processing Rules

```dot
digraph processing_rules {
    "Multiple videos?" [shape=diamond];
    "Process SEQUENTIALLY" [shape=box, style=filled, fillcolor=lightgreen];
    "Process single video" [shape=box, style=filled, fillcolor=lightgreen];
    "One video complete?" [shape=diamond];
    "More videos?" [shape=diamond];
    "All done" [shape=doublecircle];

    "Multiple videos?" -> "Process SEQUENTIALLY" [label="yes"];
    "Multiple videos?" -> "Process single video" [label="no"];
    "Process SEQUENTIALLY" -> "One video complete?";
    "One video complete?" -> "More videos?" [label="yes"];
    "More videos?" -> "Process SEQUENTIALLY" [label="yes"];
    "More videos?" -> "All done" [label="no"];
    "Process single video" -> "All done";
}
```

### CRITICAL REQUIREMENTS

**🚫 FORBIDDEN - Never Do This:**
1. ❌ **NO batch parallel processing** - Never process multiple videos simultaneously
2. ❌ **NO quality reduction** - Never simplify output or reduce quality for speed
3. ❌ **NO direct document generation** - Never create markdown files directly
4. ❌ **NO verbose multi-video output** - Never show full details for multiple videos
5. ❌ **NO creating scripts for speed/efficiency** - Never write Python scripts to "optimize" or "speed up" processing

**✅ REQUIRED - Always Do This:**
1. ✅ **Sequential processing ONLY** - Process videos one by one, wait for each to complete
2. ✅ **Full quality always** - Use recommended Whisper model, complete analysis
3. ✅ **Delegate to obsidian-knowledge-writer** - Always call obsidian-knowledge-writer skill for document generation
4. ✅ **Card-style progress for multiple videos** - Show compact progress cards, not detailed logs
5. ✅ **Use existing scripts ONLY** - Only use simple_analyze.py, never create new scripts

### Workflow

```
Single Video:
  视频文件 → 提取音频 (ffmpeg) → 转录 (Whisper) →
  调用 obsidian-knowledge-writer skill → 完成
  [Show detailed progress]

Multiple Videos:
  For each video in sequence:
    📹 [1/5] video1.mp4 ⏳ Transcribing...
    📹 [1/5] video1.mp4 ✅ Done → Calling obsidian-knowledge-writer
    📹 [2/5] video2.mp4 ⏳ Transcribing...
    📹 [2/5] video2.mp4 ✅ Done → Calling obsidian-knowledge-writer
    ...
  [Show card-style progress only, no detailed logs]
```

**Key Features:**
- ✅ Sequential processing (one video at a time)
- ✅ Full quality transcription (Whisper)
- ✅ Delegates to obsidian-knowledge-writer for complete document generation
- ✅ Zero external API cost for transcription
- ✅ Cloud sync via OneDrive (handled by obsidian-knowledge-writer)

## Quick Reference

| Task | Command | Output |
|------|---------|--------|
| **分析单个视频** | `python3 simple_analyze.py <video> [author]` | 转录 → 调用 obsidian-knowledge-writer → 完整知识文档 |
| **分析多个视频** | 逐个运行 simple_analyze.py（串行处理） | 每个视频完整处理，卡片式进度展示 |
| 测试转录 | `python3 test_transcribe.py <video>` | 仅显示转录结果，不生成文档 |
| 检查依赖 | `./setup.sh` | 安装 Whisper、ffmpeg、PyYAML |

**IMPORTANT:** No batch processing script. Process videos one by one for quality assurance.

## Implementation

### Architecture

```
simple_analyze.py (orchestrator)
    ↓
├── Extract audio (ffmpeg)
├── Transcribe (Whisper)
└── Delegate to obsidian-knowledge-writer skill
    ↓
    Complete knowledge document generation
    ↓
    OneDrive/知识库/{topic}/video-{hash}-{title}.md
```

**This skill's responsibility:** Transcription only
**obsidian-knowledge-writer's responsibility:** Document generation, categorization, OneDrive storage

### Quick Start

```bash
# 1. Install dependencies
./setup.sh
brew install ffmpeg  # macOS

# 2. Analyze single video
python3 simple_analyze.py "/path/to/video.mp4"

# 3. With author name (recommended)
python3 simple_analyze.py "/path/to/video.mp4" "作者名"

# 4. For multiple videos - process ONE BY ONE
for video in /path/to/videos/*.mp4; do
    python3 simple_analyze.py "$video" "作者名"
    # Wait for obsidian-knowledge-writer to complete before next video
done
```

**CRITICAL:** Never run multiple `simple_analyze.py` processes in parallel. Quality requires sequential processing.

**How to get videos:**
1. 抖音 App → 分享 → 保存本地 → 传输到电脑
2. 在线工具：https://snaptik.app/ 或 https://douyin.wtf/

**Output:**
- Transcript file: `./douyin_analysis/{video}-转录.txt`
- Final document: Generated by obsidian-knowledge-writer skill
  - Location: `OneDrive/知识库/{topic}/video-{hash}-{title}.md`
  - Format: Complete 8-module knowledge document with YAML frontmatter
  - Index: Automatically updated in `OneDrive/知识库/index.md`

### Integration with obsidian-knowledge-writer

After transcription completes, this skill:
1. Passes transcript to obsidian-knowledge-writer skill
2. obsidian-knowledge-writer performs:
   - Deep content analysis (Claude)
   - Topic categorization
   - Complete 8-module document generation
   - YAML frontmatter metadata
   - Traditional→Simplified Chinese conversion
   - OneDrive storage
   - Index updating

See `obsidian-knowledge-writer` skill documentation for output format details.

### Configuration

Edit `config.yaml` to customize:

```yaml
# Whisper model
whisper:
  model: "small"  # Recommended: small (balanced quality/speed)
  language: "zh"

# Output options
output:
  keep_local_transcript: true
  show_transcript: true
```

**Model Selection:**
- Use `small` for balanced quality and speed (RECOMMENDED)
- Never downgrade to `base` just for speed - quality is priority
- Only use `medium` if transcription quality is poor

## Red Flags - STOP and Reconsider

These thoughts mean you're about to violate the rules:

| Thought | Reality |
|---------|---------|
| "I can process these videos in parallel for speed" | NO. Sequential processing is mandatory for quality assurance. |
| "User wants it fast, let me batch process" | NO. User wants quality results. Speed is secondary. |
| "I'll use base model to save time" | NO. Use small model minimum. Quality cannot be compromised. |
| "I can generate a simple markdown directly" | NO. Always delegate to obsidian-knowledge-writer for complete documents. |
| "Let me show all transcription details for these 10 videos" | NO. Multiple videos = card-style progress only. |
| "User said 'quick', I should simplify output" | NO. 'Quick' means efficient workflow, not reduced quality. |
| "Batch processing is more efficient" | NO. Quality assurance requires sequential processing. |
| "I can skip obsidian-knowledge-writer for simple cases" | NO. Always use obsidian-knowledge-writer. No exceptions. |
| "Let me write a quick script to automate this" | NO. Never create scripts. Use existing simple_analyze.py only. |
| "I'll create a batch script to speed things up" | NO. Creating scripts = taking shortcuts = violating quality standards. |
| "A simple Python loop would be faster" | NO. Faster ≠ better. Quality requires using existing tools properly. |
| "Let me write a wrapper to optimize the workflow" | NO. The workflow is already optimized. Don't create scripts. |

**All of these mean: Follow the Processing Rules strictly. No shortcuts.**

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

**Fix:** Check config.yaml model setting:
```yaml
whisper:
  model: "small"  # Recommended default
```

If still poor, use `medium` model (slower but more accurate).

**NEVER downgrade to `base` for speed - quality is priority.**

### ❌ Trying to Batch Process

**Problem:** Attempting to run multiple videos in parallel

**Fix:** This is forbidden. Process videos sequentially:
```bash
# ❌ WRONG - parallel processing
python3 simple_analyze.py video1.mp4 &
python3 simple_analyze.py video2.mp4 &

# ✅ CORRECT - sequential processing
python3 simple_analyze.py video1.mp4
python3 simple_analyze.py video2.mp4
```

### ❌ Not Calling obsidian-knowledge-writer

**Problem:** Generating markdown files directly

**Fix:** This skill only transcribes. Always delegate to obsidian-knowledge-writer for document generation.

## Performance Notes

**Processing time per video (with 'small' model):**
- Audio extraction: ~5s
- Transcription: ~30s-2min (depends on video length)
- obsidian-knowledge-writer processing: ~1-2min (Claude analysis)

**Total:** ~2-4 minutes per video

**Important:**
- Sequential processing is mandatory (one video at a time)
- Never sacrifice quality for speed
- obsidian-knowledge-writer ensures complete, accurate knowledge documents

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
   🤖 使用 Whisper 转录音频（模型: small）...
   ✅ 转录完成，文本长度: 1234 字符

   📝 调用 obsidian-knowledge-writer skill...

[obsidian-knowledge-writer 完成文档生成]

============================================================
✅ 处理完成！
============================================================
📄 知识文档已保存到 OneDrive 知识库
💡 完整的 8 模块知识结构，包含 Claude 深度分析
============================================================
```

### Example 2: 多视频串行处理（卡片式进度）

```bash
# Sequential processing of multiple videos
for video in /path/to/videos/*.mp4; do
    python3 simple_analyze.py "$video" "作者名"
done
```

**Output (Card-Style Progress):**
```
============================================================
📹 批量处理：共 5 个视频（串行处理）
============================================================

📹 [1/5] flux_tutorial_1.mp4
   ⏳ 转录中...
   ✅ 转录完成 → 调用 obsidian-knowledge-writer
   ✅ 文档已保存

📹 [2/5] flux_tutorial_2.mp4
   ⏳ 转录中...
   ✅ 转录完成 → 调用 obsidian-knowledge-writer
   ✅ 文档已保存

📹 [3/5] flux_tutorial_3.mp4
   ⏳ 转录中...
   ✅ 转录完成 → 调用 obsidian-knowledge-writer
   ✅ 文档已保存

[... 继续直到完成所有视频 ...]

============================================================
✅ 全部完成！处理了 5 个视频
============================================================
```

**Note:** No detailed transcription logs for multiple videos - only card-style progress.

### Example 3: Claude Code Integration

After transcription, obsidian-knowledge-writer automatically:
- Analyzes content with Claude
- Generates complete 8-module knowledge document
- Categorizes by topic
- Saves to OneDrive with YAML frontmatter
- Updates knowledge base index

No manual intervention needed.

## Real-World Impact

**Before:**
- Video content scattered, hard to reference
- Manual note-taking time-consuming
- Knowledge fragmented across sources

**After:**
- Unified OneDrive knowledge base (via obsidian-knowledge-writer)
- Auto-categorized by topic
- Complete 8-module knowledge documents with Claude analysis
- Searchable (Spotlight, OneDrive search)
- Synced across devices
- Structured for AI consumption

**Use Cases:**
- Building AI prompt library from tutorial videos
- Learning technical skills (coding, design, etc.)
- Organizing educational content
- Creating personal knowledge base

**Quality Assurance:**
- Sequential processing ensures consistent quality
- obsidian-knowledge-writer provides complete analysis
- No shortcuts or quality compromises

## Dependencies

**System:**
- Python 3.8+
- openai-whisper
- ffmpeg
- PyYAML
- pathlib, hashlib, re (built-in)

**Skills:**
- obsidian-knowledge-writer skill (for document generation)

**Install:**
```bash
./setup.sh
brew install ffmpeg  # macOS
```
