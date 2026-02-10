# Video Prompt Generator Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a professional video prompt generator skill that creates cinema-grade prompts for Kling/Seedance/Veo/Sora platforms with intelligent scene analysis and bilingual output.

**Architecture:** Claude Code skill with dynamic platform capability detection, multi-modal image analysis, scene-aware prompt generation using cinematography frameworks, and iterative refinement workflow.

**Tech Stack:** Claude Code Skills (skill.json + SKILL.md), WebSearch for platform updates, Read tool for image analysis, structured markdown output.

---

## Task 1: Create Basic Skill Structure

**Files:**
- Create: `skills/video-prompt-generator/skill.json`
- Create: `skills/video-prompt-generator/SKILL.md`

**Step 1: Create skill directory**

```bash
mkdir -p skills/video-prompt-generator
```

**Step 2: Create skill.json**

File: `skills/video-prompt-generator/skill.json`

```json
{
  "name": "video-prompt-generator",
  "description": "Generate cinema-grade video prompts from images for Kling/Seedance/Veo/Sora - intelligent scene analysis, bilingual output, platform-optimized"
}
```

**Step 3: Verify skill.json format**

```bash
cat skills/video-prompt-generator/skill.json | python3 -m json.tool
```

Expected: Valid JSON output with no errors

**Step 4: Commit skill structure**

```bash
git add skills/video-prompt-generator/skill.json
git commit -m "feat: create video-prompt-generator skill structure"
```

---

## Task 2: Write SKILL.md Header and Overview

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`

**Step 1: Create SKILL.md with front matter and overview**

File: `skills/video-prompt-generator/SKILL.md`

```markdown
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
```

**Step 2: Verify SKILL.md has valid front matter**

```bash
head -n 5 skills/video-prompt-generator/SKILL.md
```

Expected: Should show YAML front matter with name and description

**Step 3: Commit header and overview**

```bash
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add SKILL.md header and overview"
```

---

## Task 3: Implement Workflow Section

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`

**Step 1: Add workflow section to SKILL.md**

Append to `skills/video-prompt-generator/SKILL.md`:

```markdown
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
```

**Step 2: Verify workflow section is complete**

```bash
grep -A 5 "## Workflow" skills/video-prompt-generator/SKILL.md
```

Expected: Should show workflow section with Phase 1-7

**Step 3: Commit workflow section**

```bash
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add complete workflow with 7 phases"
```

---

## Task 4: Implement Output Format Section

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`

**Step 1: Add output format template**

Append to `skills/video-prompt-generator/SKILL.md`:

```markdown
## Output Format

### Structured Bilingual Template

```markdown
# 🎬 Video Prompt - {Platform Name}

## 📋 基本信息 | Basic Info
- **平台 Platform**: {Platform + Version}
- **场景类型 Scene Type**: {人物/风景/产品/动物/混合}
- **图片模式 Image Mode**: {单图/首尾帧}
- **创意方向 Creative Direction**: {mood, motion, style, narrative}

---

## 📸 主体描述 | Subject Description

### 中文
{Detailed subject description in Chinese: visual features, textures, details, emotional state, narrative role}

### English
{Detailed subject description in English}

---

## 🎬 动作设计 | Motion & Dynamics

### 中文
{Motion description in Chinese: primary motion (speed curve, inertia, weight), secondary motion (breathing, micro-expressions), timing control (fps, slow-motion)}

### English
{Motion description in English}

---

## 🎥 镜头语言 | Cinematography

### 中文
{Cinematography in Chinese: lens specs (focal length, aperture, DOF), camera movement (trajectory, speed), composition (rule of thirds, visual balance), narrative function}

### English
{Cinematography in English}

---

## 💡 光影设计 | Lighting & Atmosphere

### 中文
{Lighting in Chinese: lighting setup (key/fill/rim), light quality (hard/soft, direction), color science (color temp, grading style, LUT references), atmospheric effects}

### English
{Lighting in English}

---

## 🎨 真实感增强 | Realism Enhancement

### 中文
{Realism in Chinese: physical accuracy (motion physics, material interaction), micro details (SSS, Fresnel, AO, GI), optical properties (motion blur, distortion, chromatic aberration), natural elements}

### English
{Realism in English}

---

## 🎵 声音设计 | Sound Design
*(Only for Veo/Seedance 2.0)*

### 中文
{Sound in Chinese: ambient layers, sync sound effects, music mood}

### English
{Sound in English}

---

## ⚙️ 技术参数建议 | Technical Parameters

- **时长 Duration**: {suggested duration}
- **分辨率 Resolution**: {suggested resolution}
- **宽高比 Aspect Ratio**: {suggested ratio}
- **帧率 Frame Rate**: {suggested fps}
- **平台优化 Platform Optimization**: {platform-specific tips}

---

## 📝 完整提示词 | Complete Prompt

### 中文版
{Natural flowing paragraph combining all sections above in Chinese, ready to paste into platform}

### English Version
{Natural flowing paragraph combining all sections above in English, ready to paste into platform}

---

## 🔄 调整建议 | Adjustment Options

如需优化，可以：
- ✨ 加强/减弱某个动作 Strengthen/weaken motion
- 🎨 改变光影氛围或色调 Change lighting/color mood
- 📹 调整镜头运动方式 Adjust camera movement
- ⏱️ 修改动作速度或时长 Modify motion speed/duration
- 💫 增加/删除某些细节 Add/remove details

请告诉我需要调整的方向！
```

### Example: Character Scene

**Example output for reference** (人物场景示例):

```markdown
# 🎬 Video Prompt - Kling AI 3.0

## 📋 基本信息
- 平台：Kling AI 3.0
- 场景类型：人物场景
- 图片模式：首尾帧（2张）
- 创意方向：温馨、缓慢优雅、电影感、叙事性

## 📸 主体描述 | Subject Description

### 中文
一位30岁左右的亚洲女性，细腻的皮肤质感可见微弱的毛孔和自然光泽，深棕色眼眸中透出温柔的情感，目光注视镜头外的某处，嘴角微扬带着若有若无的微笑。齐肩黑色直发，发丝纹理清晰，边缘有自然的光线穿透效果。穿着米色羊绒毛衣，材质柔软蓬松，有轻微的编织纹理和自然褶皱，展现真实的面料重量感。

### English
An Asian woman in her early 30s, with delicate skin texture showing subtle pores and natural luminosity. Deep brown eyes convey gentle emotion, gazing beyond the camera with a barely-there smile at the corners of her mouth. Shoulder-length straight black hair with visible strand texture and natural light transmission at the edges. Wearing a beige cashmere sweater with soft, fluffy texture, visible knit patterns and natural wrinkles that convey authentic fabric weight.

## 🎬 动作设计 | Motion & Dynamics

### 中文
【首帧→尾帧过渡】主动作：头部缓慢从45度侧面转向正面（2秒），遵循自然的颈部转动惯性，先慢后快再减速。次要动作：眼神提前0.3秒先行，随后头部跟随；发丝因惯性滞后0.2秒飘动，展现真实的物理重量感。微表情：微笑逐渐加深，眼角产生自然的细纹，眼神从思考状态过渡到专注凝视。呼吸节奏：胸腔轻微起伏（24fps节奏），肩膀有微妙的上下律动。

### English
【First→Last Frame】Primary: Head slowly turns from 45° profile to frontal (2s), natural neck rotation inertia - slow start, accelerate, decelerate. Secondary: Eyes lead 0.3s ahead, hair lags 0.2s due to inertia showing real physical weight. Micro-expressions: Smile deepens gradually, natural crow's feet at eye corners, gaze transitions from contemplative to focused. Breathing: Subtle chest rise/fall (24fps), delicate shoulder movement.

[... continue with other sections ...]
```

---
```

**Step 2: Verify output format section**

```bash
grep -A 10 "## Output Format" skills/video-prompt-generator/SKILL.md
```

Expected: Should show template structure

**Step 3: Commit output format**

```bash
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add structured bilingual output format"
```

---

## Task 5: Implement Cinema Framework Reference

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`

**Step 1: Add cinema-grade analysis framework**

Append to `skills/video-prompt-generator/SKILL.md`:

```markdown
## Cinema-Grade Analysis Framework

### Layer 1: Visual Elements

**人物 Character:**
- Face: bone structure, skin texture (pores, fine lines, sheen), micro-expressions (eyes, mouth corners)
- Body: physique, postural tension, muscle state, breathing movement
- Clothing: material physics (weight, drape, wrinkles), wear details
- Hair: strand texture, light transmission, dynamic response (wind, inertia)

**环境 Environment:**
- Spatial structure: depth, perspective, architectural details
- Materials: metal reflections, wood grain, fabric weave, glass transmission, water ripples
- Atmospheric: fog particles, volumetric light, suspended dust, heat distortion
- Time/weather: light angle, color temperature, seasonal traits

**产品 Product:**
- Material quality: metallic sheen, fabric texture, transparency, reflections
- Detail close-ups: product features, brand elements, craftsmanship
- Light effects: highlights, reflections, shadows, contours

**动物 Animal:**
- Fur/feather texture: fluffiness, sheen, detail
- Natural motion: gait, running, jumping, behavioral patterns
- Expression: eyes, ears, tail, body language

### Layer 2: Cinematography

**Focal Length:**
- Wide (16-35mm): exaggerated perspective, environmental narrative
- Standard (35-50mm): natural view, human eye perspective
- Portrait (50-85mm): close-up, emotional capture
- Telephoto (85-200mm+): compressed space, subject isolation

**Aperture & DOF:**
- f/1.4-2.8: shallow DOF, subject isolation, creamy bokeh
- f/4-5.6: moderate DOF, subject + environment
- f/8-16: deep DOF, landscape narrative

**Frame Rate:**
- 24fps: cinema standard, natural motion blur
- 48-60fps: smooth motion, sports/action
- 120fps+: slow-motion, time expansion, detail magnification

**Camera Movement:**
- Dolly/Zoom: emotional intensification, focus shift
- Pan/Tilt: spatial reveal, relationship establishment
- Tracking: character accompaniment, dynamic narrative
- Crane/Jib: perspective change, grandeur
- Handheld: documentary feel, tension
- Steadicam: smooth long-take, immersive follow
- Aerial/Drone: god's eye view, spatial majesty

### Layer 3: Lighting Aesthetics

**Lighting Setup:**
- Key Light: primary illumination, defines shape and texture
- Fill Light: shadow fill, contrast control
- Rim/Back Light: subject separation, edge definition
- Ambient: atmosphere, tonal unity

**Light Quality:**
- Hard light: strong shadows, high contrast, dramatic
- Soft light: gentle transitions, low contrast, natural
- Directionality: top/side/bottom light emotional cues

**Color Science:**
- Color temperature: warm (sunset, indoor) vs cool (dawn, hospital)
- Color mood: orange-teal contrast, monochrome
- LUT/Grading: film emulation, LOG color space, DaVinci style
- Film stock: Kodak Portra, Fuji Velvia, Cinestill

### Layer 4: Physical Realism

**Motion Physics:**
- Inertia & weight: acceleration, deceleration, momentum preservation
- Gravity response: falling, parabola, landing cushion
- Collision feedback: contact deformation, bounce, energy transfer

**Micro Realism:**
- Motion blur: direction, speed visualization
- Focus breathing: DOF micro-adjustment during focus change
- Lens distortion: wide barrel, tele pincushion
- Chromatic aberration & diffraction: optical physics

**Material Interaction:**
- SSS (Subsurface Scattering): skin, candles, marble semi-transparency
- Fresnel reflection: edge reflection enhancement (water, glass, leather)
- AO (Ambient Occlusion): crevice darkness, contact shadows
- GI (Global Illumination): indirect light bounce, color bleeding

### Layer 5: Narrative & Emotion

**Emotional Design:**
- Camera height: eye-level (equality), low-angle (noble), high-angle (smallness)
- Motion speed: slow push (tension), fast whip (chaos)
- Focus control: rack focus shifts attention, defocus expresses confusion
- Negative space: compositional void, loneliness

**Time Control:**
- Slow motion: detail magnification, emotional extension, dramatic climax
- Fast motion: time compression, passage sense, montage
- Freeze frame: time freeze, key moment

**Sound Design (Veo/Seedance 2.0):**
- Ambient layers: distant (city noise), mid (voices), close (breathing)
- Sync SFX: footsteps, fabric rustle, wind, water
- Music mood: score style, rhythm matching

---
```

**Step 2: Verify framework section**

```bash
grep -A 5 "## Cinema-Grade Analysis Framework" skills/video-prompt-generator/SKILL.md
```

Expected: Should show 5-layer framework

**Step 3: Commit framework**

```bash
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add 5-layer cinema-grade analysis framework"
```

---

## Task 6: Add Platform-Specific Guidelines

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`

**Step 1: Add platform prompt structures**

Append to `skills/video-prompt-generator/SKILL.md`:

```markdown
## Platform-Specific Prompt Structures

### Kling AI (可灵)

**Core Formula:** 主体 + 运动 + 场景

**Characteristics:**
- Supports multi-subject multi-motion, list sequentially
- Image-to-video: scene exists, focus on subject + motion
- Not sensitive to numbers, avoid specific quantities
- Difficult with complex physics (bouncing balls)

**Structure:**
```
[Detailed subject] + [Motion description] + [Scene environment (simplified for image-to-video)]
```

**Example:**
```
一位年轻女性，穿着白色连衣裙，长发随风飘动，缓慢转身微笑，柔和的自然光照射，温暖的午后氛围。镜头缓慢推进，85mm镜头，浅景深。
```

### Seedance (字节)

**Core Structure:** Subject + Motion, Background + Motion, Camera + Motion

**Characteristics:**
- Strong camera language: pan, aerial, zoom, track, follow, handheld
- Detailed character: appearance, clothing, posture
- Multi-shot transitions: "Cut to" / "Camera switching"
- No negative prompts support

**Structure:**
```
[Subject + Motion] + [Background + Motion] + [Camera + Motion]
```

**Example:**
```
一位30岁亚洲女性，穿着米色毛衣，缓慢转头面向镜头，微笑浮现。背景是柔和的室内窗光，光线温暖。相机缓慢dolly-in推进，85mm镜头，浅景深，斯坦尼康级别稳定运动。
```

### Google Veo 3.1

**Core Elements:** Subject + Cinematography + Audio

**Characteristics:**
- Understands professional cinematography and film production terms
- Supports detailed Cinematography (camera movement, composition, lens/focus)
- Supports synchronized audio generation
- 720p/1080p output

**Structure:**
```
Subject: [detailed description]
Cinematography: [camera movement + composition + lens specs + lighting]
Audio: [SFX + ambient + music mood] (optional)
```

**Example:**
```
Subject: An Asian woman in her 30s, wearing a beige cashmere sweater, slowly turning her head towards camera with a gentle smile emerging.

Cinematography: 85mm medium telephoto lens, f/1.8 aperture, shallow depth of field with creamy bokeh. Slow dolly-in camera movement, Steadicam-smooth. Soft natural window light from 45-degree left, warm color temperature 4500K, Rembrandt lighting style.

Audio: Subtle ambient room tone, soft fabric rustle, gentle breathing.
```

### OpenAI Sora 2

**Core Method:** Describe like storyboard shots

**Characteristics:**
- Recommend storyboard description: framing + DOF + motion beats + lighting/palette
- Shorter clips more reliable, suggest stitching 4-8s segments
- Supports Storyboard mode, frame-by-frame construction
- 4/8/12s duration options

**Structure:**
```
[Camera framing] + [DOF control] + [Motion beats] + [Lighting and palette]
```

**Example:**
```
Medium close-up shot of an Asian woman in her 30s, framed with rule of thirds, eyes on upper third line. Shallow depth of field, f/1.8, background softly blurred. She slowly turns her head from profile to frontal view over 2 seconds, smile gradually forming. Soft window light from left at 4500K, warm golden hour palette, natural skin tones. 24fps cinematic motion blur.
```

---
```

**Step 2: Verify platform guidelines**

```bash
grep -A 3 "## Platform-Specific Prompt Structures" skills/video-prompt-generator/SKILL.md
```

Expected: Should show 4 platform sections

**Step 3: Commit platform guidelines**

```bash
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add platform-specific prompt structures"
```

---

## Task 7: Add Best Practices and Common Mistakes

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`

**Step 1: Add best practices section**

Append to `skills/video-prompt-generator/SKILL.md`:

```markdown
## Best Practices

### Always Do

✅ **Fetch platform updates at start** - Ensures prompts match latest capabilities
✅ **Analyze images with vision** - Don't guess, use Read tool to see actual content
✅ **Identify scene type first** - Apply appropriate strategy (人物/风景/产品/动物)
✅ **Ask creative direction** - User intent shapes the prompt
✅ **Use professional terminology** - Specific lens/camera/lighting terms
✅ **Provide bilingual output** - Chinese + English for all sections
✅ **Include complete prompt** - Structured sections + ready-to-paste paragraph
✅ **Support iteration** - Allow refinement until satisfied

### Never Do

❌ **Skip platform capability check** - Outdated info = wrong prompts
❌ **Assume scene type** - Always analyze image to determine
❌ **Use vague equipment terms** - "professional camera" → specify "85mm f/1.8"
❌ **Omit physics/realism** - SSS, Fresnel, motion blur make it cinema-grade
❌ **Ignore platform differences** - Each has unique prompt structure
❌ **Generate without creative input** - Must understand user's intended mood/style
❌ **Provide only English or only Chinese** - Must be bilingual

## Common Mistakes (Anti-Patterns)

| Mistake | What Happens | Solution |
|---------|--------------|----------|
| Skipping WebSearch | Uses outdated platform info | Always search at startup |
| Not identifying scene | Generic prompt, not optimized | Classify: 人物/风景/产品/动物 |
| Vague cinematography | Lacks professional quality | Use specific: "85mm f/1.8 dolly-in" |
| Missing physics details | Output looks artificial | Add SSS, Fresnel, motion blur, AO |
| Single language only | User can't use on both platforms | Always bilingual CN+EN |
| No iterative support | Can't refine if not perfect | Allow adjustment requests |
| Wrong platform structure | Platform rejects or misinterprets | Follow platform-specific format |

## Critical Success Factors

**For Photorealistic Output:**
- Specify real camera equipment (Leica M10, 85mm f/1.4)
- Include film stock references (Kodak Portra 400)
- Describe micro-details (pores, fabric weave, individual hair strands)
- Add physical realism (SSS, Fresnel, AO, motion blur)
- Use specific lighting ratios and color temps (4500K, Rembrandt style)

**For Facial/Subject Consistency:**
- Explicitly state "preserve facial features exactly" for first/last frame
- Describe bone structure, not just "pretty face"
- Include micro-expressions and natural imperfections
- Specify motion inertia (eyes lead, head follows, hair lags)

**For Natural Motion:**
- Describe acceleration curves (slow start, accelerate, decelerate)
- Include secondary motion (breathing, hair, fabric)
- Specify timing (0.3s eye lead, 0.2s hair lag)
- Reference frame rate (24fps natural blur)

---
```

**Step 2: Verify best practices section**

```bash
grep -A 5 "## Best Practices" skills/video-prompt-generator/SKILL.md
```

Expected: Should show best practices and anti-patterns

**Step 3: Commit best practices**

```bash
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add best practices and anti-patterns"
```

---

## Task 8: Add Edge Cases and Error Handling

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`

**Step 1: Add edge cases section**

Append to `skills/video-prompt-generator/SKILL.md`:

```markdown
## Edge Cases & Error Handling

### Platform Update Failures

**If WebSearch fails to fetch platform info:**

```
⚠️ 无法获取最新平台信息，使用基准知识（可能不是最新）

继续使用以下基准信息：
• Kling AI 3.0 - 支持首尾帧，15秒，4K
• Seedance 2.0 - 支持首尾帧，强镜头语言
• Veo 3.1 - 支持首尾帧，720p/1080p
• Sora 2 - Storyboard模式，4/8/12秒
```

**Proceed with baseline** from Platform Capabilities Reference table

### Image Analysis Failures

**If Read tool cannot access image:**

```
❌ 无法读取图片：{error_message}

请检查：
• 路径是否正确
• 文件是否存在
• 是否有读取权限
• URL 是否可访问

请重新提供图片地址：
```

**If image is very low quality/unclear:**

```
⚠️ 图片质量较低，可能影响分析准确性

检测到的问题：{resolution/blur/noise}

建议：
• 提供更高分辨率图片以获得最佳效果
• 继续使用当前图片（提示词可能不够精确）

是否继续？
```

### Ambiguous Scene Type

**If scene contains multiple types (混合场景):**

```
🔍 检测到混合场景：{detected_elements}

主要元素：
• 人物：{percentage}%
• 风景：{percentage}%
• 产品：{percentage}%

将应用混合策略，平衡各元素描述权重。
主要聚焦：{primary_element}
```

**Strategy:** Identify primary subject, apply that scene strategy, incorporate other elements as secondary

### User Provides Invalid Input

**If platform selection not 1-4:**

```
❌ 无效选择，请输入 1-4 之间的数字

请重新选择目标平台：
```

**If creative direction unclear:**

```
我理解你希望：{paraphrased_intent}

是否正确？如果不对，请更详细说明你期望的：
• 情绪/氛围
• 动作风格
• 镜头感觉
```

### Iteration Adjustment Unclear

**If user says "adjust" but doesn't specify what:**

```
请告诉我具体需要调整什么方面：

• 动作（速度、幅度、节奏）
• 光影（色温、光质、氛围）
• 镜头（角度、运动方式、焦距）
• 细节（增加什么、删除什么）

或直接描述期望的改变：
```

### Platform Limitations

**If user requests unsupported feature:**

```
⚠️ {Platform} 当前不支持：{requested_feature}

替代方案：
• {Alternative_1}
• {Alternative_2}

是否采用替代方案？
```

---
```

**Step 2: Verify edge cases section**

```bash
grep -A 5 "## Edge Cases" skills/video-prompt-generator/SKILL.md
```

Expected: Should show error handling scenarios

**Step 3: Commit edge cases**

```bash
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add edge cases and error handling"
```

---

## Task 9: Add Footer and Integration Notes

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`

**Step 1: Add final sections**

Append to `skills/video-prompt-generator/SKILL.md`:

```markdown
## Testing Recommendations

**Test each platform:**
- Kling: Test with 1 image and 2 images (first/last frame)
- Seedance: Test camera movement descriptions
- Veo: Test with audio requirements
- Sora: Test single image Storyboard mode

**Test each scene type:**
- 人物场景: Portrait with facial expressions
- 风景场景: Landscape with atmospheric effects
- 产品场景: Product rotation/reveal
- 动物场景: Pet with natural behaviors

**Test iteration:**
- Request motion adjustment
- Request lighting change
- Request camera angle modification
- Verify only requested parts change

## Integration with Other Skills

**Complements:**
- `@image-prompt-generator` - For still image generation (not video)
- Can use image-prompt-generator output images as video-prompt-generator input

**Workflow:**
```
User → image-prompt-generator → Generate reference image
     → video-prompt-generator → Animate the image
```

## Success Metrics

**Skill succeeds when:**
- ✅ Platform info is current (fetched at runtime)
- ✅ Scene type correctly identified (人物/风景/产品/动物)
- ✅ Prompt uses professional cinematography terminology
- ✅ Output is bilingual (Chinese + English)
- ✅ Structured sections + complete paragraph both provided
- ✅ Platform-specific format correctly applied
- ✅ User can iterate until satisfied
- ✅ Generated video (when user creates it) matches prompt intent

**Quality indicators:**
- Uses specific equipment names (85mm f/1.8, not "telephoto lens")
- Includes physics details (SSS, Fresnel, motion blur)
- Describes motion with timing (2s transition, 0.3s eye lead)
- References cinematography (Rembrandt lighting, dolly-in, rule of thirds)
- Specifies technical params (24fps, 4K, 4500K color temp)

---

**Version:** 1.0
**Last Updated:** 2026-02-10
**Status:** Implementation Complete
```

**Step 2: Verify footer**

```bash
tail -20 skills/video-prompt-generator/SKILL.md
```

Expected: Should show testing, integration, and success metrics

**Step 3: Commit final sections**

```bash
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: add testing, integration notes, and success metrics"
```

---

## Task 10: Final Verification and Testing

**Files:**
- Read: `skills/video-prompt-generator/skill.json`
- Read: `skills/video-prompt-generator/SKILL.md`

**Step 1: Verify skill.json is valid JSON**

```bash
cat skills/video-prompt-generator/skill.json | python3 -m json.tool
```

Expected: Valid JSON output, no syntax errors

**Step 2: Verify SKILL.md has all sections**

```bash
grep "^## " skills/video-prompt-generator/SKILL.md
```

Expected output should include:
```
## Overview
## When to Use
## Core Features
## Platform Capabilities Reference
## Workflow
## Output Format
## Cinema-Grade Analysis Framework
## Platform-Specific Prompt Structures
## Best Practices
## Common Mistakes
## Edge Cases & Error Handling
## Testing Recommendations
## Integration with Other Skills
## Success Metrics
```

**Step 3: Check SKILL.md front matter**

```bash
head -5 skills/video-prompt-generator/SKILL.md
```

Expected:
```
---
name: video-prompt-generator
description: Generate cinema-grade video prompts...
---
```

**Step 4: Verify file structure**

```bash
ls -la skills/video-prompt-generator/
```

Expected:
```
skill.json
SKILL.md
```

**Step 5: Check total line count**

```bash
wc -l skills/video-prompt-generator/SKILL.md
```

Expected: ~800-1200 lines (comprehensive skill documentation)

**Step 6: Final commit**

```bash
git add skills/video-prompt-generator/
git commit -m "feat: complete video-prompt-generator skill implementation

Implements cinema-grade video prompt generator with:
- Dynamic platform capability updates (Kling/Seedance/Veo/Sora)
- Intelligent scene recognition (人物/风景/产品/动物)
- 5-layer cinematography analysis framework
- Bilingual structured output (CN+EN)
- Platform-specific prompt formats
- Iterative refinement support
- Comprehensive error handling

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"
```

**Step 7: Verify git log**

```bash
git log --oneline -5
```

Expected: Should show all commits from Task 1-10

---

## Task 11: Manual Testing (Required)

**Cannot automate - requires Claude Code to execute**

**Step 1: Test skill invocation**

In Claude Code, run:
```
/video-prompt-generator
```

**Expected behavior:**
1. Shows welcome message
2. Fetches platform info (15-30s)
3. Shows updated platform capabilities
4. Prompts for platform selection

**Step 2: Test with sample image (人物场景)**

**Provide test image path:**
```
/Users/kakarrot/Pictures/portrait.jpg
```
(Or any portrait image path)

**Expected:**
1. Analyzes image successfully
2. Identifies as "人物场景"
3. Shows detailed analysis
4. Asks for creative direction
5. Generates bilingual structured prompt
6. Offers iteration option

**Step 3: Test iteration**

**After prompt generated, say:**
```
动作太快了，改成缓慢一点
```

**Expected:**
- Regenerates prompt with slower motion description
- Keeps other sections unchanged
- Asks if satisfied

**Step 4: Test other scene types**

Repeat with:
- Landscape image (风景场景)
- Product image (产品场景)
- Animal image (动物场景)

**Expected:** Different strategies applied for each

**Step 5: Test platform differences**

Try different platforms (Kling, Seedance, Veo, Sora)

**Expected:** Different prompt structures for each

**Step 6: Test first/last frame**

For Kling/Seedance/Veo:
- Choose "2 images (first/last frame)"
- Provide two different images

**Expected:**
- Prompts for both images
- Generates transition description
- Motion describes change from first to last frame

**Step 7: Test error handling**

- Provide invalid image path → Should show error and retry prompt
- Provide unclear creative direction → Should ask for clarification
- Skip platform update (simulate network failure) → Should use baseline info with warning

---

## Post-Implementation

**After all tasks complete:**

**Step 1: Return to main branch**

```bash
cd /Users/kakarrot/Developer/skillsets
git worktree list
```

**Step 2: Use finishing-a-development-branch skill**

**REQUIRED SUB-SKILL:** Use `@finishing-a-development-branch` to:
- Review implementation
- Decide merge strategy
- Clean up worktree

**Step 3: Update project documentation**

If merged to main, add to `.claude/CLAUDE.md`:
```markdown
**3. video-prompt-generator** (`/video-prompt-generator`)
- 图生视频提示词生成器
- 支持 Kling/Seedance/Veo/Sora 平台
- 智能场景识别与电影级分析
- 双语结构化输出
```

---

## Summary

**Total Tasks:** 11 tasks
- Tasks 1-10: Implementation (automated commits)
- Task 11: Manual testing (requires Claude Code execution)

**Estimated Time:** 2-3 hours

**Key Files Created:**
- `skills/video-prompt-generator/skill.json` (~5 lines)
- `skills/video-prompt-generator/SKILL.md` (~1000 lines)

**Dependencies:**
- WebSearch tool (for platform updates)
- Read tool (for image analysis)
- Claude's vision capabilities (for scene recognition)

**Next Steps After Implementation:**
1. Manual testing with real images
2. Iterate based on test results
3. Use @finishing-a-development-branch
4. Merge to main
5. Update CLAUDE.md
6. Deploy and use in production

---

**Plan Status:** Ready for execution
**Execution Method:** Use `@executing-plans` or `@subagent-driven-development`
