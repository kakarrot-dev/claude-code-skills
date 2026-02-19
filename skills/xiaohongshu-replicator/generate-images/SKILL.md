---
name: xiaohongshu-replicator:generate-images
description: 读取 prompts.md，逐张调用 Poe API（nano-banana-pro）生成配图并保存到 out/ 目录
---

# AI 图片生成

## 职责

读取 `prompts.md` 中的所有提示词，调用 Poe API（nano-banana-pro）逐张生成配图，保存到输出目录。

## 前置条件

- 环境变量 `POE_API_KEY` 已设置
- 已安装依赖：`pip install fastapi-poe httpx`
- `{参考文件夹}/out/prompts.md` 已生成

## 执行步骤

### 1. 检查前置条件

确认以下信息：
- `POE_API_KEY` 是否已设置（询问用户或检查环境变量）
- `out/prompts.md` 是否存在

### 2. 调用生成脚本

运行以下命令：

```bash
python "$HOME/.claude/skills/xiaohongshu-replicator/generate-images/generate_image.py" \
  "{参考文件夹}/out/prompts.md" \
  "{参考文件夹}/out"
```

**重新生成单张图时**，追加第三个参数指定图片序号：

```bash
python "$HOME/.claude/skills/xiaohongshu-replicator/generate-images/generate_image.py" \
  "{参考文件夹}/out/prompts.md" \
  "{参考文件夹}/out" \
  --index N
```

### 3. 等待生成完成

脚本会逐张生成，输出进度和结果：
```
共 N 张图片待生成

[1/N] 生成 image_1.jpg ...
  ✅ 已保存：.../out/image_1.jpg

[2/N] 生成 image_2.jpg ...
  ✅ 已保存：.../out/image_2.jpg
```

### 4. 处理失败情况

如果某张图生成失败：
```
⚠️  以下图片生成失败，请使用 prompts.md 中对应提示词手动生成：[N]
```

提示用户：
- 打开 `out/prompts.md`，找到对应 `## Image N` 章节
- 在 Poe 网页版（nano-banana-pro）或其他 AI 图像工具中手动生成
- 保存为 `image_N.jpg` 放入 `out/` 目录

### 5. 生成完成后

输出：
```
✅ 所有配图已生成，请等待审核...
```

自动触发 `xiaohongshu-replicator:review` 审核。

## 环境变量设置方法

```bash
# 临时设置（当前会话有效）
export POE_API_KEY="your_api_key_here"

# 永久设置（添加到 ~/.zshrc 或 ~/.bashrc）
echo 'export POE_API_KEY="your_api_key_here"' >> ~/.zshrc
```
