# Douyin Content Analyzer

抖音视频内容分析工具 - 智能、自动化、云端同步

## ✨ 特点

- 🎙️ **音频转录**：使用 OpenAI Whisper 高精度识别中文
- 🏷️ **主题识别**：自动分类（AI绘画、AI视频生成、提示词工程、ComfyUI、编程等）
- 📚 **统一知识库**：输出到 OneDrive，多 skill 共享，按主题分类
- 📊 **智能索引**：自动更新 index.md，支持多来源合并
- ☁️ **云端同步**：OneDrive 自动同步，多设备访问
- 💰 **零成本**：本地运行，无需外部 API
- 🚀 **一键运行**：单命令完成全流程

## 🚀 快速开始

### 1. 安装依赖

```bash
./setup.sh
brew install ffmpeg  # macOS
```

### 2. 获取视频文件

**方式 A：抖音 App 直接保存（推荐）**
- 打开视频 → 分享 → 保存本地
- 通过 AirDrop/数据线传输到电脑

**方式 B：在线工具下载**
- https://snaptik.app/
- https://douyin.wtf/

### 3. 分析视频

```bash
# 单个视频
python3 simple_analyze.py "/path/to/video.mp4" "作者名"

# 批量分析目录
python3 batch_analyze.py ./videos/ "作者名"
```

### 4. 查看结果

- **知识条目**：`OneDrive/知识库/{主题}/dy-{video_id}-{标题}.md`
- **统一索引**：`OneDrive/知识库/index.md`

## 📊 完整工作流程

```
本地视频文件
    ↓
提取音频 (ffmpeg)
    ↓
转录文字 (Whisper)
    ↓
主题识别 (关键词匹配)
    ↓
生成结构化知识条目 (Markdown 模板)
    ↓
保存到 OneDrive 知识库 (按主题分类)
    ↓
更新统一索引 (智能合并)
```

**输出示例：**

```
============================================================
✅ 处理完成！
============================================================
📄 知识条目: OneDrive/知识库/AI绘画/dy-abc123-flux提示词技巧.md
🏷️  主题分类: AI绘画
💡 下一步：可以用 Claude Code 进一步完善知识条目内容
============================================================
```

## 📋 文件说明

| 文件 | 用途 |
|------|------|
| `simple_analyze.py` | **单视频分析** - 完整分析流程（转录 + 主题识别 + 知识库生成 + 索引更新） |
| `batch_analyze.py` | **批量分析** - 分析目录下所有视频文件 |
| `topic_detector.py` | 主题识别模块（基于关键词匹配） |
| `knowledge_generator.py` | 知识库生成模块（Markdown 模板） |
| `index_updater.py` | 索引更新模块（智能合并） |
| `config.yaml` | **配置文件** - OneDrive 路径、Whisper 模型、主题关键词 |
| `setup.sh` | 依赖安装脚本 |
| `download_helper.sh` | 手动下载备用方案说明 |
| `SKILL.md` | 详细使用文档 |

## 🎯 使用示例

### 基础用法

```bash
cd /path/to/douyin-content-analyzer/
python3 simple_analyze.py "/Users/kakarrot/Downloads/video.mp4"
```

### 批量处理

```bash
for video in /path/to/videos/*.mp4; do
    python3 simple_analyze.py "$video" "博主名称"
done
```

### 测试主题识别

```bash
python3 topic_detector.py "今天教大家用 Flux 模型生成图片，提示词是..."
```

### 手动更新索引

```bash
python3 index_updater.py
```

### Claude Code 后续完善

生成知识条目后，用 Claude Code 进一步完善：

```
"请读取 ~/Library/CloudStorage/OneDrive-个人/知识库/AI绘画/dy-abc123-video.md
分析转录内容并完善：
1. 内容概述（2-3句话）
2. 提取核心知识点（3-5个）
3. 如果有提示词，完整记录原文
4. 总结实用技巧"
```

## ⚙️ 配置选项

### Whisper 模型选择

编辑 `config.yaml`：

```yaml
whisper:
  model: "base"    # 快速（推荐日常使用）
  # model: "small"   # 平衡（推荐）
  # model: "medium"  # 高精度（慢）
```

### 主题关键词自定义

```yaml
topic_detection:
  keywords:
    AI绘画:
      - "您的自定义关键词"
      - "视频中常出现的专业术语"
    自定义主题:
      - "关键词1"
      - "关键词2"
```

### OneDrive 路径

```yaml
knowledge_base:
  root_path: "/Users/{your-username}/Library/CloudStorage/OneDrive-个人/知识库"
```

## 🔧 故障排除

### ffmpeg 未找到

```bash
brew install ffmpeg  # macOS
sudo apt install ffmpeg  # Linux
```

### Whisper 识别不准确

使用更大的模型（编辑 `config.yaml`）：

```yaml
whisper:
  model: "small"  # 或 "medium"
```

### OneDrive 路径不存在

```bash
mkdir -p ~/Library/CloudStorage/OneDrive-个人/知识库
```

或在 `config.yaml` 中修改路径。

### 主题识别总是"其他"

检查转录内容，自定义关键词（编辑 `config.yaml` 的 `topic_detection.keywords`）。

### 配置文件找不到

确保在 skill 目录下运行：

```bash
cd /Users/kakarrot/Developer/skillsets/skills/douyin-content-analyzer/
python3 simple_analyze.py ./video.mp4
```

## 💡 为什么选择这个方案？

### vs. 手动笔记

| 对比项 | 手动笔记 | 本工具 |
|--------|---------|--------|
| 时间成本 | ⏰ 10-30分钟/视频 | ⚡ 1-3分钟/视频 |
| 内容完整性 | ⚠️ 可能遗漏 | ✅ 完整转录 |
| 组织方式 | 📝 散乱 | 📚 主题分类 |
| 可搜索性 | ❌ 难搜索 | ✅ 全文搜索 |
| 多设备访问 | ❌ 本地 | ☁️ 云端同步 |

### vs. 纯转录工具

| 对比项 | 纯转录 | 本工具 |
|--------|--------|--------|
| 输出格式 | 📄 纯文本 | 📋 结构化 Markdown |
| 分类管理 | ❌ 无 | ✅ 自动主题分类 |
| 知识整合 | ❌ 孤立 | ✅ 统一知识库 |
| 索引检索 | ❌ 无 | ✅ 自动索引 |
| AI 友好 | ⚠️ 需处理 | ✅ 开箱即用 |

### vs. POE API 方案

| 对比项 | POE API 方案 | 本方案 |
|--------|-------------|--------|
| 成本 | ❌ 可能收费 | ✅ 免费 |
| 配置复杂度 | ❌ 需要 cookies/keys | ✅ 开箱即用 |
| 灵活性 | ⚠️ 固定格式 | ✅ 高度可定制 |
| 主题识别 | ❌ 无 | ✅ 自动识别 |
| 知识库集成 | ❌ 无 | ✅ OneDrive 统一管理 |

## 🌟 实际应用场景

- **AI 提示词库**：收集抖音 AI 绘画教程中的提示词技巧
- **技术学习**：整理编程、设计等技术教程视频
- **知识沉淀**：将碎片化视频内容转化为结构化知识
- **团队协作**：通过 OneDrive 共享知识库
- **AI 训练素材**：为 RAG 系统提供知识源

## 📚 更多信息

- 查看 `SKILL.md` 获取完整文档
- 查看 `config.yaml` 了解所有配置选项
- 查看 `知识库/index.md` 浏览已收集的知识条目

## 🏗️ 架构

```
simple_analyze.py (主程序)
├── topic_detector.py (主题识别)
├── knowledge_generator.py (知识库生成)
└── index_updater.py (索引更新)
    ↓
OneDrive/知识库/
  ├── AI绘画/
  ├── AI视频生成/
  ├── ComfyUI/
  ├── 编程/
  ├── 提示词工程/
  ├── 其他/
  └── index.md (统一索引)
```

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

---

**Made with ❤️ for building unified knowledge bases from video content**
