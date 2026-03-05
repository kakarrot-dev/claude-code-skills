---
name: video-prompt-generator
description: 从图片生成 AI 视频提示词，支持 Kling/Seedance/Veo/Sora 等平台，提供智能场景分析、电影级运动物理和双语结构化输出。当需要图生视频提示词时使用。
---

# 视频提示词生成器

## 概述

为AI视频生成平台从图片生成专业电影级视频提示词。运用摄影专业知识分析图片，应用平台特定最佳实践，输出优化的照片级真实感双语结构化提示词。

## 使用场景

适用于：
- 用户请求AI视频生成提示词
- 图片转视频（image-to-video）
- 目标平台：Kling AI、Seedance、Google Veo或OpenAI Sora
- 需要电影级真实感和一致性
- 首尾帧过渡（支持的平台）

## 核心功能

- **动态平台更新**：自动获取所有平台的最新功能和提示词指南
- **智能场景分析**：自动识别场景类型（人物/风景/产品/动物）并应用专门策略
- **电影级框架**：5层分析（视觉元素、摄影、光线、物理、叙事）
- **双语输出**：结构化中英文提示词
- **智能输入适配**：根据平台首尾帧支持处理1-2张图片
- **迭代优化**：支持提示词调整直到满意

## 平台能力参考

平台能力在运行时动态获取。基准知识：

| 平台 | 首尾帧 | 最长时长 | 分辨率 | 特长 |
|------|--------|---------|--------|------|
| Kling AI | ✅ 支持 | 15秒 | 4K | 多主体动作，音频同步 |
| Seedance | ✅ 支持 | - | - | 镜头语言，详细人物 |
| Veo 3.1 | ✅ 支持 | - | 720p/1080p | 专业术语，同步音频 |
| Sora 2 | ⚠️ 分镜 | 4/8/12秒 | 多种 | 多帧序列 |

---

## 工作流程

### 阶段1：启动&平台更新

**启动时宣布：**
```
🎬 视频提示词生成器
Video Prompt Generator

正在获取最新平台信息... ⏳
```

**操作：获取最新平台能力**

使用WebSearch工具并行查询：
- `"Kling AI {version} 2026 prompt guide first last frame"`
- `"Seedance 2.0 2026 image-to-video prompt best practices"`
- `"Google Veo 3.1 2026 first last frame cinematography"`
- `"OpenAI Sora 2 2026 storyboard prompt guide"`

**从结果中提取：** 当前版本号、首尾帧支持状态、最长时长和分辨率、核心提示词结构要求、新功能

**如果搜索失败：** 使用上方平台能力参考表中的基准知识

### 阶段2：平台选择

**提示用户：**
```
请选择目标平台：

1. Kling AI - 多主体动作，4K输出
2. Seedance - 强镜头语言，详细人物描述
3. Google Veo 3.1 - 专业摄影术语，同步音频
4. Sora 2 - 分镜模式，多帧序列

请输入选择（1-4）：
```

### 阶段3：图片输入

**逻辑：**
- Kling/Seedance/Veo：支持单图或首尾帧（2张）
- Sora：仅支持单图（Storyboard模式）

**使用Read工具**分析提供的图片

### 阶段4：图片分析&场景识别

**识别场景类型：** 人物/风景/产品/动物/混合

**提取：** 视觉元素、光线、构图、动作/情感线索

### 阶段5：创意方向询问

询问用户4个方向：情绪/氛围、动作类型、镜头风格、故事性

### 阶段5.5：时间状态询问

**触发条件：** 动作类型 != "静态微动"

提示用户选择：
1. **过去式（情绪残留）** — 刚刚发生过，余韵未散
2. **现在式（动态进行）** ⭐ 推荐 — 正在发生中
3. **将来式（张力触发）** — 即将发生，蓄势待发

时间补偿机制详见 [time-compensation.md](time-compensation.md)

### 阶段6：生成电影级提示词

**步骤1：生成运动时间轴（如已选择时间状态）**

根据时间状态和动作类型，自动生成运动时间轴：

**起始状态（根据时间状态）：**
- 过去式 → 从动作结束状态开始
- 现在式 → 从动作进行中的某个自然状态开始
- 将来式 → 从动作准备状态开始

**速度曲线（根据动作类型）：**
- 缓慢优雅 → ease-in-out（10%-70%-20%）
- 快速激烈 → linear 或 ease-in（70%-30%）
- 柔和自然 → ease-out（30%-70%）

**物理细节（必须包含至少3项）：** 惯性系统（头发/衣物/配饰）、重力响应、次要运动（呼吸/眼神/微表情）、环境响应（光照一致性）

运动物理框架详见 [motion-physics.md](motion-physics.md)

**步骤2：按场景类型应用策略**

根据识别的类型应用场景特定策略（人物/风景/产品/动物），关注材质细节、物理表现和平台特定提示词结构。

平台特定提示词结构详见 [platform-reference.md](platform-reference.md)

**步骤3：真实感三重系统（自动应用）**

基于场景类型，从三个维度重置 AI 默认渲染逻辑：材质层、光线结构、真实感焦点分配。

真实感三重系统详见 [realism-system.md](realism-system.md)

**生成双语结构化输出**（见下方输出格式）

### 阶段7：迭代优化

呈现提示词并询问是否满意。如需调整，识别调整类型（动作/光影/镜头/细节），仅重新生成受影响部分。

### 阶段7.1：人物一致性建议（条件触发）

**触发条件：** 场景类型为人物或混合场景时显示。

人物一致性工作流详见 [character-consistency.md](character-consistency.md)

### 阶段8：电影美学建议

**触发条件：** 用户确认满意后自动触发。包含3轮：美学参考选择 → 风格锁定参数 → 运镜规划建议。

电影美学框架详见 [film-aesthetics.md](film-aesthetics.md)

---

## 输出格式

### 结构化双语模板

```markdown
# 🎬 视频提示词 - {平台名称}

## 📋 基本信息 | Basic Info
- **平台 Platform**: {平台+版本}
- **场景类型 Scene Type**: {人物/风景/产品/动物/混合}
- **图片模式 Image Mode**: {单图/首尾帧}
- **创意方向 Creative Direction**: {情绪, 动作, 风格, 叙事}

---

## 📸 主体描述 | Subject Description
### 中文
{中文详细主体描述}
### English
{英文详细主体描述}

---

## 🎬 动作设计 | Motion & Dynamics
### 中文
**时间状态/运动时间轴/速度曲线/物理真实感/环境响应**
### English
**Time State/Motion Timeline/Speed Curve/Physical Realism/Environment Response**

---

## ✨ 真实感处方 | Realism Formula
### 中文
**场景类型/核心重置/材质层/光线结构/真实感焦点分配**
### English
**Scene Type/Core Reset/Material Layer/Light Structure/Realism Focus Distribution**

---

## 🎥 镜头语言 | Cinematography
### 中文/English
{镜头参数、运动、构图、叙事功能}

---

## 💡 光影设计 | Lighting & Atmosphere
### 中文/English
{光线布置、质量、色彩科学、大气效果}

---

## 🎨 真实感增强 | Realism Enhancement
### 中文/English
{物理准确性、微观细节、光学属性、自然元素}

---

## 🎵 声音设计 | Sound Design
*（仅Veo/Seedance 2.0）*
### 中文/English
{环境层、同步音效、音乐情绪}

---

## ⚙️ 技术参数建议 | Technical Parameters
- **时长/分辨率/宽高比/帧率/平台优化**

---

## 📝 完整提示词 | Complete Prompt
### 中文版
{整合的自然段落，可直接粘贴到平台}
### English Version
{英文版自然段落}

---

## 🔄 调整建议 | Adjustment Options
如需优化：加强/减弱动作、改变光影、调整镜头、修改速度、增删细节
```

---

## 最佳实践

### 始终执行

✅ 启动时获取平台更新 | ✅ 用视觉分析图片 | ✅ 先识别场景类型
✅ 询问创意方向 | ✅ 使用专业术语 | ✅ 双语输出 | ✅ 支持迭代

### 绝不执行

❌ 跳过平台能力检查 | ❌ 假设场景类型 | ❌ 使用模糊设备术语
❌ 省略物理/真实感 | ❌ 忽略平台差异 | ❌ 不询问创意输入就生成 | ❌ 只提供单语

## 关键成功因素

- **照片级真实**：指定真实相机设备、胶片参考、微观细节、物理真实感
- **面部/主体一致性**：描述骨骼结构、包含微表情和自然瑕疵、指定运动惯性
- **自然运动**：描述加速曲线、包含次要运动、参考帧率

---

## 参考资料

以下参考手册在需要时按需加载：

- 真实感三重系统详见 [realism-system.md](realism-system.md)
- 电影美学框架详见 [film-aesthetics.md](film-aesthetics.md)
- 运动物理框架详见 [motion-physics.md](motion-physics.md)
- 人物一致性工作流详见 [character-consistency.md](character-consistency.md)
- 时间补偿机制详见 [time-compensation.md](time-compensation.md)
- 平台特性对比详见 [platform-reference.md](platform-reference.md)

---

## 与其他技能集成

**互补：**
- `image-prompt-generator` - 用于静态图像生成（非视频）
- 可以使用image-prompt-generator输出图像作为video-prompt-generator输入

---

**版本：** 2.2
**最后更新：** 2026-02-18
**状态：** Phase 2 更新（真实感三重系统 + 电影美学建议）

**变更日志：**
- v2.2 (2026-02-18): 新增阶段6步骤3（真实感三重系统）、阶段8（电影美学建议）、真实感处方输出模块
- v2.1 (2026-02-18): 新增阶段5.5（时间状态）、阶段6运动时间轴、阶段7.1人物一致性建议
- v1.0 (2026-02-10): 初始版本
