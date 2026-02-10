---
name: video-prompt-generator
description: Generate cinema-grade video prompts from images for Kling/Seedance/Veo/Sora - intelligent scene analysis, bilingual output, platform-optimized
---

# Video Prompt Generator

## Overview

Generate professional, cinema-grade video prompts from images for AI video generation platforms. Analyzes images with cinematography expertise, applies platform-specific best practices, and produces bilingual structured prompts optimized for photorealistic output.

## When to Use

Use when:
- User requests video prompts for AI video generation
- Converting images to video (image-to-video)
- Targeting: Kling AI, Seedance, Google Veo, or OpenAI Sora
- Need cinema-grade realism and consistency
- First/last frame transitions (where supported)

## Core Features

- **Dynamic Platform Updates**: Auto-fetch latest capabilities and prompt guidelines for all platforms
- **Intelligent Scene Analysis**: Automatically identifies scene type (人物/风景/产品/动物) and applies specialized strategies
- **Cinema-Grade Framework**: 5-layer analysis (visual elements, cinematography, lighting, physics, narrative)
- **Bilingual Output**: Structured Chinese + English prompts
- **Smart Input Adaptation**: Handles 1-2 images based on platform first/last frame support
- **Iterative Refinement**: Supports prompt adjustment until satisfied

## Platform Capabilities Reference

Platform capabilities are fetched dynamically at runtime. Baseline knowledge:

| Platform | First/Last Frame | Max Duration | Resolution | Specialty |
|----------|------------------|--------------|------------|-----------|
| Kling AI | ✅ Yes | 15s | 4K | Multi-subject motion, audio sync |
| Seedance | ✅ Yes | - | - | Camera language, detailed character |
| Veo 3.1 | ✅ Yes | - | 720p/1080p | Professional terminology, sync audio |
| Sora 2 | ⚠️ Storyboard | 4/8/12s | Various | Multi-frame sequences |

---

## Workflow

### Phase 1: Startup & Platform Update

**Announce at start:**
```
🎬 Video Prompt Generator
摄影级视频提示词生成器

正在获取最新平台信息... ⏳
```

**Action: Fetch latest platform capabilities**

Use WebSearch tool with these queries (parallel):
- `"Kling AI {version} 2026 prompt guide first last frame"`
- `"Seedance 2.0 2026 image-to-video prompt best practices"`
- `"Google Veo 3.1 2026 first last frame cinematography"`
- `"OpenAI Sora 2 2026 storyboard prompt guide"`

**Extract from results:**
- Current version number
- First/last frame support status
- Max duration and resolution
- Core prompt structure requirements
- New features

**If search fails:** Use baseline knowledge from Platform Capabilities Reference table above

**Present to user:**
```
✅ 平台信息已更新（2026-MM-DD）

📱 Kling AI {version}
   • 支持首尾帧控制
   • 最长 {duration}，{resolution}
   • 核心：主体 + 运动 + 场景

[Similar blocks for other platforms]
```

### Phase 2: Platform Selection

**Prompt user:**
```
请选择目标平台：

1. Kling AI - 多主体动作，4K输出
2. Seedance - 强镜头语言，详细人物描述
3. Google Veo 3.1 - 专业摄影术语，同步音频
4. Sora 2 - 分镜模式，多帧序列

请输入选择（1-4）：
```

**Store selection:** Remember chosen platform for later steps

### Phase 3: Image Input

**Logic:**
```
IF platform IN [Kling, Seedance, Veo]:
    ASK: "提供几张图片？
          1. 单图生视频（1张）
          2. 首尾帧过渡（2张）"

    IF user chooses 2:
        REQUEST: "请提供第一帧图片地址（本地路径或URL）："
        REQUEST: "请提供最后一帧图片地址（本地路径或URL）："
    ELSE:
        REQUEST: "请提供图片地址（本地路径或URL）："

ELSE IF platform == Sora:
    NOTIFY: "Sora 使用 Storyboard 模式，仅支持单图输入"
    REQUEST: "请提供图片地址（本地路径或URL）："
```

**Use Read tool** to analyze provided image(s)

### Phase 4: Image Analysis & Scene Recognition

**Analyze image using Claude's vision:**

**Identify scene type:**
- 人物场景: Faces, bodies, gestures present
- 风景场景: Natural/architectural elements, no people
- 产品场景: Products, objects, commercial items
- 动物场景: Animals, pets
- 混合场景: Multiple categories

**Extract:**
- Visual elements: subject, background, materials, colors
- Lighting: direction, quality (hard/soft), color temperature
- Composition: framing, perspective, depth
- Existing motion/emotion cues

**Present analysis:**
```
🔍 图片分析结果：

场景类型：{scene_type}
主体：{subject_description}
环境：{environment}
光影：{lighting_analysis}
构图：{composition}
材质：{materials}
```

### Phase 5: Creative Direction Inquiry

**Ask user (multi-select or custom):**

**1. 情绪/氛围：**
- 欢快 / 悲伤 / 紧张 / 温馨 / 史诗感 / 神秘 / 浪漫
- 自定义：_______

**2. 动作类型：**
- 缓慢优雅 / 快速激烈 / 柔和自然 / 静态微动
- 自定义：_______

**3. 镜头风格：**
- 电影感 / 纪录片 / 广告 / MV / Vlog / 艺术实验
- 自定义：_______

**4. 故事性：**
- 叙事性 / 抽象艺术 / 写实记录 / 情感表达
- 自定义：_______

**Store responses** for prompt generation

### Phase 6: Generate Cinema-Grade Prompt

**Apply scene-specific strategy** based on identified type:

**人物场景 Strategy:**
- Emphasize: facial features, skin texture, micro-expressions
- Detail: clothing physics, hair dynamics, breathing
- Priority: facial consistency, natural motion inertia

**风景场景 Strategy:**
- Emphasize: atmospheric effects, light changes, spatial depth
- Detail: camera movement (dolly, crane, aerial), natural dynamics
- Priority: environmental realism, seasonal characteristics

**产品场景 Strategy:**
- Emphasize: material properties, reflections, texture
- Detail: rotation/reveal motions, macro details
- Priority: surface quality, lighting highlights

**动物场景 Strategy:**
- Emphasize: fur/feather texture, natural behaviors
- Detail: gait, motion physics, eye contact
- Priority: authentic animal movement

**Apply platform-specific prompt structure:**

**Kling Format:**
```
[主体详细描述] + [动作描述] + [场景环境（如图生视频则简化）]
```

**Seedance Format:**
```
[Subject + Motion] + [Background + Motion] + [Camera + Motion]
```

**Veo Format:**
```
Subject: [detailed description]
Cinematography: [lens specs + movement + composition + lighting]
Audio: [sound effects + ambient + music] (optional)
```

**Sora Format:**
```
[Camera framing] + [Depth of field] + [Motion beats] + [Lighting and palette]
```

**Generate bilingual structured output** (see Output Format below)

### Phase 7: Iterative Refinement

**Present prompt and ask:**
```
✅ 提示词已生成！

这个提示词符合你的期望吗？

• 满意 - 完成，可以使用
• 需要调整 - 告诉我具体调整方向
```

**If "需要调整":**

**Identify adjustment type from user feedback:**
- 动作相关: "太慢"/"太快"/"加强XX动作" → Adjust motion description
- 光影相关: "太暖"/"太冷"/"更戏剧化" → Modify lighting/color
- 镜头相关: "换个角度"/"改变运动方式" → Change cinematography
- 细节相关: "加强XX"/"删除XX" → Add/remove specific elements

**Regenerate** only the affected sections, keep rest unchanged

**Loop** until user says "满意"

---
