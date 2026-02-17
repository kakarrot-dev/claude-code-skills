# video-prompt-generator v2.2 Phase 2 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 为 video-prompt-generator 添加真实感三重系统（阶段6升级）和电影美学建议（新阶段8），让生成的提示词从"AI感"变成"物理真实感"，并提供完整的电影美学工作流指导。

**Architecture:** 在现有 SKILL.md 的阶段6末尾插入"步骤3：真实感三重系统"（4种场景处方，自动应用，无需用户额外操作）；在阶段7.1之后新增阶段8（三轮电影美学建议，全平台自然语言格式）；扩展输出格式模板新增真实感处方模块；文件末尾追加两章参考手册；更新版本号至 v2.2。所有改动通过修改单一文件 `SKILL.md` 实现，向后完全兼容。

**Tech Stack:** Markdown（Claude skill 提示词），无外部依赖

**设计文档：**
`docs/plans/2026-02-18-video-prompt-generator-v2-phase2-design.md`

---

## 背景

当前 v2.1 的 `SKILL.md` 共 996 行，主要插入点如下：

| 行号 | 位置 |
|------|------|
| 260 | **步骤2：按场景类型应用策略**（v2.2在其后插入步骤3） |
| 308-309 | `**生成双语结构化输出**` → `### 阶段7`（步骤3插入此处） |
| 432-434 | `---` → `## 输出格式`（阶段8插入此处） |
| 509 | `---`（动作设计末尾，真实感处方模块插入此处）|
| 845 | 版本号行（更新至 v2.2）|
| 996 | 文件末尾（参考手册两章追加此处）|

---

## Task 1: 阶段6 - 插入步骤3真实感三重系统

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md:308-309`

**Step 1: 读取当前插入点**

```bash
sed -n '306,312p' skills/video-prompt-generator/SKILL.md
```

Expected: 显示 `**生成双语结构化输出**（见下方输出格式）` 后紧跟 `### 阶段7：迭代优化`

---

**Step 2: 在"生成双语结构化输出"行与"阶段7"之间插入步骤3**

找到：
```markdown
**生成双语结构化输出**（见下方输出格式）

### 阶段7：迭代优化
```

替换为：
```markdown
**生成双语结构化输出**（见下方输出格式）

**步骤3：真实感三重系统（自动应用）**

基于场景类型，重置 AI 的默认渲染逻辑：

> **核心理念：** AI 会默认"优化"画面（磨皮、堆光、平均分配），这导致假感。真实感来自"重置"这些默认行为。

**人物/混合场景处方：**

材质层（皮肤从"审美层"→"材质层"）：
- 使用：亚光陶瓷肤感、细微毛孔纹理、自然肤色不均、柔光折痕质地
- 避免：光滑、完美、无瑕、高光、光泽（这些词触发 AI"优化"皮肤 → 油腻塑料感）

光线结构（建立体积，而非叠加氛围）：
- 明确：主光方向+覆盖范围 + 高光分布部位（额头/鼻梁/颧骨）+ 阴影保留区（眼窝/鼻翼/下颌）
- 比例：明暗对比4:1，补光强度30%
- 避免：氛围光、情绪光、整体柔和（这些词让 AI 把光堆在脸上 → 油腻高光）

真实感焦点（打破 AI 的平均分配天性）：
- 焦点区域（眼部）：细节100%，眼睛/睫毛/虹膜极致清晰
- 主要区域（鼻嘴）：细节70%，丰富但不过度
- 次要区域（脸颊/额头）：细节50%，适中
- 边缘区域（耳朵/发际）：细节30%，柔和简化

**风景/环境场景处方：**

材质层（空间层次，拆开描述，不用整体概括）：
- 前景：[具体元素]，距相机近，作为框架或视觉引导
- 中景：[具体元素]，主体所在，清晰度最高
- 远景：[具体元素]，大气透视，自然渐虚

光线结构（四维度必须写清）：
- 时间 + 光源类型 + 强度 + 方向
- 遮挡规律：[主体经过遮挡物时的光影变化，如"树木周期性遮挡"]
- 天气状态：作为环境性格（影响大气/色温/能见度），非装饰词

真实感焦点（视觉中心原则）：
- 视觉中心（主体景物）：清晰度100%
- 中景过渡：自然景深，适度清晰
- 远景：大气透视渐虚，细节30%

**产品场景处方：**

材质层（物理属性描述，非审美描述）：
- 材质类型：[哑光/镜面/金属/布料/玻璃]
- 反射特性：高光类型（长条/圆形/柔边）+ 反射率
- 表面纹理：[具体纹理描述，避免"高质感""精致"等模糊词]

光线结构（三点布光原则）：
- 主光：方向+强度，形成主要高光和阴影面
- 补光：30-50%强度，填充阴影面
- 背光：产品轮廓分离背景，强度适中
- 高光落点：明确在[具体部位]，形状[类型]

真实感焦点（卖点区域集中）：
- 产品卖点区域：细节100%，材质感最强
- 其他展示面：细节60%，服务整体美观
- 背景/衬托：细节20%，简洁不抢镜

**动物场景处方：**

材质层（毛发/羽毛结构描述）：
- 毛发层次：[顺逆方向、密度、层次感描述]
- 毛发走向：[生长方向，如"从背部中线向两侧分开"]
- 皮肤/鳞片（如可见）：[纹理描述]

光线结构（自然光逻辑）：
- 主光来源和方向（自然光为主）
- 毛发逆光效果：[是否有透光感，光线穿透毛发的表现]
- 体积阴影分布：[身体各部分明暗描述]

真实感焦点（生命感集中在眼部）：
- 眼部：细节100%，神态最重要，眼睛反光清晰
- 面部毛发：细节70%，纹理层次清晰
- 身体：细节50%，蓬松感/量感为主
- 四肢/尾部：细节30%，自然过渡

### 阶段7：迭代优化
```

---

**Step 3: 验证插入正确**

```bash
grep -n "步骤3\|真实感三重\|材质层\|光线结构\|真实感焦点\|亚光陶瓷\|空间层次" skills/video-prompt-generator/SKILL.md | head -20
```

Expected: 显示步骤3的所有关键词，行号在 310-420 区间

---

**Step 4: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: 阶段6 步骤3 添加真实感三重系统（4种场景处方）"
```

---

## Task 2: 新增阶段8 - 电影美学建议

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`（在 `---\n\n## 输出格式` 之前插入）

**Step 1: 读取当前插入点**

```bash
grep -n "## 输出格式" skills/video-prompt-generator/SKILL.md
```

Expected: 找到"## 输出格式"所在行号

---

**Step 2: 在 `---` 与 `## 输出格式` 之间插入阶段8**

找到（阶段7.1结尾处）：
```markdown
---

## 输出格式
```

替换为：
```markdown
### 阶段8：电影美学建议

**触发条件：** 所有场景自动触发（在迭代优化确认满意后）

**逻辑：**
```
如果 用户说"满意"：
    进入阶段8（电影美学建议）
如果 用户输入"跳过"：
    结束，输出完整提示词
```

**Round 1：美学参考选择**

```
## 🎬 电影美学参考（可选）

想要进一步提升画面的电影质感？请选择参考方向：

A. 参考电影风格
   输入你喜欢的电影名称，AI 拆解其视觉参数
   例："银翼杀手2049"、"花样年华"、"1917"、"降临"、"罗马"

B. 选择色彩体系
   1. 柯达胶片风（暖颗粒感，温暖底色）
   2. 富士冷调（冷淡清新，精致细腻）
   3. ARRI 数字质感（自然层次，专业感）
   4. 复古褪色（低饱和，年代感）
   5. 高对比冷调（蓝绿暗调，压迫感）

C. 跳过，保持当前风格

请输入选择（A+电影名/B+序号/C）：
```

**Round 1 处理逻辑：**
- 用户输入A + 电影名 → 拆解电影拍摄参数：相机型号模拟、主要焦段、色彩风格、标志性构图手法
- 用户输入B + 序号 → 调取对应色彩体系描述词和胶片/数字质感词汇
- 用户输入C → 跳过 Round 1-2，直接到 Round 3

**Round 2：风格锁定参数输出**

基于 Round 1 生成"风格锁定描述"（自然语言，可直接复用到任何平台）：

```
📌 风格锁定参数（可直接复用）

画面模拟 [相机/胶片类型]，
[画幅比例] 宽银幕画幅（[情绪效果]），
[色彩风格]色调基底，[颗粒/数字质感]质感，
构图锁定：[主要构图原则]，
光线方向一致，高光控制在[明确位置]，
阴影保留轮廓不过度提亮，
禁止：数码锐化、过饱和、文字水印、AI美颜滤镜
```

**画幅比例参考（根据情绪自动建议）：**
- 史诗感/壮阔 → 2.39:1 宽银幕
- 标准电影感 → 1.85:1
- 亲密/日常 → 1.33:1
- 竖屏/社交 → 9:16（仅Kling AI建议）

**Round 3：运镜规划建议**

基于动作类型和平台时长，输出镜头顺序建议：

```
🎥 建议运镜顺序

① 环绕镜头（2-3秒）：展示主体与空间的关系
   — 镜头绕主体旋转，从[正面]环绕到[侧面45度]
   — 速度：缓慢匀速

② 推进镜头（2-3秒）：聚焦情绪中心
   — 从[中景]平滑推进到[特写]
   — 速度：ease-in（逐渐加速感）

③ 特写镜头（1-2秒，可选）：强化关键细节或情绪
   — 焦点：[眼部/手部/产品关键细节]
   — 保持静止，让情绪呼吸

💡 建议分段独立生成，后期用 Premiere/Final Cut 拼接
   转场：0.2-0.3秒溶解，保持节奏自然

最终完成！提示词已生成，电影美学建议已提供。
```

---

## 输出格式
```

---

**Step 3: 验证插入正确**

```bash
grep -n "阶段8\|电影美学\|Round 1\|Round 2\|Round 3\|风格锁定\|运镜规划" skills/video-prompt-generator/SKILL.md | head -20
```

Expected: 显示阶段8的所有关键词

---

**Step 4: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: 新增阶段8 电影美学建议（三轮美学指导，全平台自然语言）"
```

---

## Task 3: 输出格式 - 新增真实感处方模块

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md:509`（动作设计末尾 `---` 与镜头语言之间）

**Step 1: 读取当前插入点**

```bash
grep -n "## 🎥 镜头语言" skills/video-prompt-generator/SKILL.md
```

Expected: 找到"## 🎥 镜头语言"所在行号

---

**Step 2: 在动作设计 `---` 与 `## 🎥 镜头语言` 之间插入真实感处方模块**

找到：
```markdown
- [Other environmental interaction]

---

## 🎥 镜头语言 | Cinematography
```

替换为：
```markdown
- [Other environmental interaction]

---

## ✨ 真实感处方 | Realism Formula

### 中文

**场景类型：** [人物/风景/产品/动物]
**核心重置：** [AI对该场景的默认假感行为]

**材质层：**
{[场景对应材质描述处方，如"亚光陶瓷肤感，细微毛孔纹理，自然肤色不均"]}

**光线结构：**
{[明暗关系描述，如"主光右上45度，高光在额头/鼻梁/颧骨，阴影4:1对比"]}

**真实感焦点分配：**
- 焦点区域（100%）：[最真实的区域，细节极致]
- 主要区域（70%）：[次真实，丰富但不过度]
- 次要区域（50%）：[适中，服务整体]
- 边缘区域（30%）：[简化，柔和自然过渡]

### English

**Scene Type:** [Human/Landscape/Product/Animal]
**Core Reset:** [AI's default behavior causing fake look]

**Material Layer:**
{[Material description prescription in English]}

**Light Structure:**
{[Lighting structure in English, e.g., "key light from upper right 45°, highlights on forehead/nose bridge/cheekbones"]}

**Realism Focus Distribution:**
- Primary focus (100%): [most detailed area]
- Secondary area (70%): [supporting detail, rich but not excessive]
- Transition area (50%): [moderate, serves overall composition]
- Peripheral area (30%): [simplified, soft natural falloff]

---

## 🎥 镜头语言 | Cinematography
```

---

**Step 3: 验证插入正确**

```bash
grep -n "真实感处方\|Realism Formula\|材质层\|光线结构\|真实感焦点分配\|Realism Focus" skills/video-prompt-generator/SKILL.md | head -15
```

Expected: 在输出格式区域内找到上述关键词

---

**Step 4: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: 输出格式新增真实感处方模块（中英双语）"
```

---

## Task 4: 在文件末尾追加两章参考手册

**Files:**
- Modify: `skills/video-prompt-generator/SKILL.md`（文件末尾，版本号之前）

**Step 1: 确认当前文件末尾结构**

```bash
grep -n "## 与其他技能\|版本：\|最后更新\|变更日志" skills/video-prompt-generator/SKILL.md
```

Expected: 找到版本号区域的行号

---

**Step 2: 在版本号之前插入两章参考手册**

找到：
```markdown
**版本：** 2.1
**最后更新：** 2026-02-18
**状态：** Phase 1 更新（时间补偿机制 + 人物一致性工作流）
```

替换为：
```markdown
---

## 真实感三重系统（参考手册）

### 为什么 AI 画面会假？

> AI 视频/图像假的根源：AI 有三个"好心办坏事"的默认行为

| AI 默认行为 | 导致结果 | 重置方向 |
|------------|---------|---------|
| 皮肤 = 需要优化的视觉效果 | 磨皮提亮 → 油腻塑料感 | 皮肤 = 材质物理属性 |
| 光线 = 需要叠加的氛围效果 | 光效堆叠 → 高光集中油腻 | 光线 = 建立体积的结构 |
| 真实感 = 平均分配到全画面 | 每处都差不多 → 无重点假感 | 真实感 = 焦点集中，其他降级 |

### 维度1：材质层（Material Layer）

**原理：** 把主体从"审美层"拉回"材质层"

```
审美层描述（错误）：
"皮肤光滑完美" → AI优化 → 磨皮+提亮+加光泽 → 油腻塑料感

材质层描述（正确）：
"亚光陶瓷肤感，细微可见的毛孔纹理，
自然的肤色不均，非完美但真实的皮肤表面"
→ AI物理渲染 → 真实材质感
```

**各场景材质词汇：**

| 场景 | 推荐词汇 | 避免词汇 |
|------|---------|---------|
| 人物皮肤 | 亚光陶瓷肤感、细微毛孔、自然肤色不均、柔光折痕 | 光滑、完美、无瑕、高光、光泽 |
| 风景环境 | 前景/中景/远景分别描述 + 空间距离 | "美丽的背景"等整体概括 |
| 产品材质 | 哑光/镜面+反射特性+表面纹理 | "高质感""精致"等模糊词 |
| 动物毛发 | 毛发层次+顺逆方向+密度 | "蓬松可爱""自然"等模糊词 |

### 维度2：光线结构（Light Structure）

**原理：** 先用光线建立体积，再谈氛围

```
氛围光（错误）：
"柔和温暖的光线" → AI把光加到脸上 → 高光集中 → 油腻

结构光（正确）：
"主光从右上45度照射，覆盖脸部右侧2/3区域，
明暗分界线从额头中线延伸到下巴，
高光分布在：额头右侧、鼻梁、右颧骨，
左侧脸部保持柔和阴影，补光30%，明暗对比4:1"
→ AI建立脸部体积 → 高光有位置 → 自然不油
```

**光线结构四要素：**
1. **方向**：从哪里来，照到哪里（必须明确）
2. **范围**：覆盖多大区域（用分数/百分比描述）
3. **高光位置**：具体在哪些部位（列举）
4. **阴影分布**：暗部在哪里，保留多深（不要全提亮）

### 维度3：真实感焦点（Realism Focus）

**原理：** AI天生追求均匀，需要明确打破平均分配

```
错误：
"整张图都要真实细节丰富"
→ AI平均分配 → 每处都差不多 → 假（无重点）

正确：
"焦点锁定在眼部（100%细节），
鼻嘴区域丰富（70%），
脸颊外侧适中（50%），
额头耳朵简化（30%）"
→ AI资源集中在焦点 → 有主次层次 → 真实
```

**各场景焦点策略：**

| 场景 | 焦点（100%） | 主要（70%） | 次要（30-50%） |
|------|------------|-----------|-------------|
| 人物 | 眼部/睫毛/虹膜 | 鼻嘴区域 | 脸颊/额头/耳朵 |
| 风景 | 视觉中心（主体景物） | 中景过渡 | 远景（大气透视渐虚） |
| 产品 | 产品卖点区域 | 其他展示面 | 背景衬托 |
| 动物 | 眼部（神态） | 面部毛发 | 身体/四肢 |

---

## 电影美学研究框架（参考手册）

### 为什么要研究电影美学？

> JSON格式不能让画面变好看，只能让结果更可靠。
> 让画面真正有电影感的是：对美学有研究的创作者 + 精确的参数描述。

**美学研究的价值：**
- 你对美学研究越透彻，画面出来的效果越好越稳定
- 参考电影是最好的美学研究素材（有大量技术资料可查）

### 参考电影拆解方法

**研究四维度：**

**1. 相机系统**
```
研究：相机品牌型号 + 数字/胶片 + 传感器特性
例：《银翼杀手2049》→ ARRI Alexa XT，大画幅传感器，低光性能优秀
```

**2. 镜头特性**
```
研究：主要焦段 + 光圈 + 变形/球面
例：主要使用35-50mm中焦段，大光圈T1.3-T2.8，变形宽银幕镜头
```

**3. 画幅比例**
```
常见画幅：
- 2.39:1 → 宽银幕，史诗感，视野宏大
- 1.85:1 → 标准电影，平衡感
- 1.43:1 → IMAX，震撼感
- 1.33:1 → 老电影，亲密感/年代感
```

**4. 色彩体系**
```
胶片参考：
- 柯达 Vision3 500T → 温暖颗粒感，暗部细节丰富
- 柯达 Portra 400 → 柔和肤色，低对比
- 富士 Velvia → 高饱和风景感
- 富士 Pro 400H → 冷调柔和

数字参考：
- ARRI Log C → 自然层次，专业质感
- RED IPP2 → 鲜艳对比，电影感
```

### 风格锁定描述公式

```
画面模拟 [相机/胶片类型]，
[画幅比例] 宽银幕画幅，
[色彩风格] 色调基底，[颗粒/数字] 质感，
构图锁定：[主要构图原则]，
光线方向一致，高光控制在 [明确位置]，
阴影保留轮廓不过度提亮，
禁止：数码锐化、过饱和、文字水印
```

### 运镜顺序模板

```
镜头1 - 环绕（展示）：
绕主体旋转，展示空间关系
起始角度：[正面] → 结束角度：[侧面45度]
速度：缓慢匀速 / 时长：2-3秒

镜头2 - 推进（聚焦）：
向主体情绪中心推进
起始：[中景] → 结束：[特写]
速度：ease-in / 时长：2-3秒

镜头3 - 特写（情绪）：
静止，让情绪在画面中呼吸
焦点：[眼部/关键细节]
时长：1-2秒

→ 剪辑：0.2-0.3秒溶解转场
```

### 常见电影风格速查

| 风格 | 代表作 | 色彩基调 | 画幅 | 标志性手法 |
|------|--------|---------|------|----------|
| 赛博朋克 | 银翼杀手2049 | 橙蓝对比，高对比 | 2.39:1 | 雨夜、霓虹、烟雾 |
| 文艺情绪 | 花样年华 | 暖红调，低饱和 | 1.85:1 | 慢镜头、旗袍、窄巷 |
| 战争史诗 | 1917 | 冷灰调，desaturated | 1.85:1 | 长镜头、手持、自然光 |
| 科幻冷淡 | 降临 | 冷蓝灰调，雾感 | 2.39:1 | 大景深、极简构图 |
| 意式写实 | 罗马 | 黑白高对比 | 1.85:1 | 街景、自然光 |

---

**版本：** 2.1
**最后更新：** 2026-02-18
**状态：** Phase 1 更新（时间补偿机制 + 人物一致性工作流）
```

---

**Step 3: 验证追加正确**

```bash
grep -n "真实感三重系统.*参考\|电影美学研究框架\|材质词汇\|运镜顺序模板\|常见电影风格" skills/video-prompt-generator/SKILL.md
```

Expected: 在文件后半部分找到这些标题

---

**Step 4: 检查文件总行数**

```bash
wc -l skills/video-prompt-generator/SKILL.md
```

Expected: 行数约 1350-1500（原 996 行 + 新增约 400-500 行）

---

**Step 5: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/SKILL.md
git commit -m "feat: 添加真实感三重系统、电影美学研究框架参考手册"
```

---

## Task 5: 更新版本信息至 v2.2

**Files:**
- Modify: `skills/video-prompt-generator/skill.json`
- Modify: `skills/video-prompt-generator/SKILL.md`（版本号行）

**Step 1: 读取当前文件**

```bash
cat skills/video-prompt-generator/skill.json
grep -n "版本：\|最后更新\|状态：\|变更日志" skills/video-prompt-generator/SKILL.md
```

Expected: 版本显示 2.1

---

**Step 2: 更新 skill.json**

将 description 替换为：
```json
{
  "name": "video-prompt-generator",
  "description": "Generate cinema-grade video prompts - time state, motion timeline, realism formula (material/light/focus), cinematic aesthetics workflow, character consistency, bilingual for Kling/Seedance/Veo/Sora"
}
```

---

**Step 3: 更新 SKILL.md 版本号**

找到：
```markdown
**版本：** 2.1
**最后更新：** 2026-02-18
**状态：** Phase 1 更新（时间补偿机制 + 人物一致性工作流）

**变更日志：**
- v2.1 (2026-02-18): 新增阶段5.5（时间状态）、阶段6运动时间轴、阶段7.1人物一致性建议
- v1.0 (2026-02-10): 初始版本
```

替换为：
```markdown
**版本：** 2.2
**最后更新：** 2026-02-18
**状态：** Phase 2 更新（真实感三重系统 + 电影美学建议）

**变更日志：**
- v2.2 (2026-02-18): 新增阶段6步骤3（真实感三重系统）、阶段8（电影美学建议）、真实感处方输出模块
- v2.1 (2026-02-18): 新增阶段5.5（时间状态）、阶段6运动时间轴、阶段7.1人物一致性建议
- v1.0 (2026-02-10): 初始版本
```

---

**Step 4: 验证**

```bash
tail -15 skills/video-prompt-generator/SKILL.md
cat skills/video-prompt-generator/skill.json
```

Expected: 版本显示 2.2

---

**Step 5: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/video-prompt-generator/skill.json skills/video-prompt-generator/SKILL.md
git commit -m "chore: 更新版本号至 v2.2"
```

---

## Task 6: 功能验证测试

**Files:**
- 无需修改文件，纯验证

**Step 1: 验证全文关键词覆盖**

```bash
echo "=== 真实感三重系统 ===" && grep -c "步骤3\|真实感三重\|材质层\|光线结构\|真实感焦点" skills/video-prompt-generator/SKILL.md
echo "=== 材质处方词汇 ===" && grep -c "亚光陶瓷\|空间层次\|三点布光\|毛发层次" skills/video-prompt-generator/SKILL.md
echo "=== 阶段8 ===" && grep -c "阶段8\|电影美学\|Round 1\|Round 2\|Round 3\|风格锁定" skills/video-prompt-generator/SKILL.md
echo "=== 输出格式 ===" && grep -c "Realism Formula\|真实感处方" skills/video-prompt-generator/SKILL.md
echo "=== 参考手册 ===" && grep -c "电影美学研究框架\|运镜顺序模板\|常见电影风格" skills/video-prompt-generator/SKILL.md
echo "=== 版本号 ===" && grep "版本：" skills/video-prompt-generator/SKILL.md
```

Expected（各行均 > 0）：
```
=== 真实感三重系统 ===
8+
=== 材质处方词汇 ===
4+
=== 阶段8 ===
6+
=== 输出格式 ===
2+
=== 参考手册 ===
3+
=== 版本号 ===
**版本：** 2.2
```

---

**Step 2: 验证完整阶段结构**

```bash
grep -n "### 阶段" skills/video-prompt-generator/SKILL.md
```

Expected:
```
阶段1：启动&平台更新
阶段2：平台选择
阶段3：图片输入
阶段4：图片分析&场景识别
阶段5：创意方向询问
阶段5.5：时间状态询问
阶段6：生成电影级提示词
阶段7：迭代优化
阶段7.1：人物一致性建议（条件触发）
阶段8：电影美学建议
```

---

**Step 3: 回归验证 v2.1 核心功能未被破坏**

```bash
grep -c "WebSearch\|场景类型\|创意方向\|Kling格式\|Seedance格式\|Veo格式\|Sora格式\|SSS\|菲涅尔\|运动时间轴\|时间状态" skills/video-prompt-generator/SKILL.md
```

Expected: 所有关键词仍存在（总数 >= 15）

---

**Step 4: 无未提交改动确认**

```bash
cd /Users/kakarrot/Developer/skillsets
git status
```

Expected: `nothing to commit, working tree clean`（video-prompt-generator 目录）

---

## Task 7: 最终整合提交

**Files:**
- 无需修改，执行最终检查

**Step 1: 查看完整 git 日志**

```bash
cd /Users/kakarrot/Developer/skillsets
git log --oneline -10
```

Expected: 显示 Task 1-6 的所有提交记录

---

**Step 2: 最终文件状态检查**

```bash
wc -l skills/video-prompt-generator/SKILL.md
echo "---"
cat skills/video-prompt-generator/skill.json
```

Expected:
- SKILL.md 行数约 1350-1500
- skill.json description 已更新

---

**Step 3: 如有未提交改动，统一提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git status
# 如有未提交的改动（仅 video-prompt-generator 目录）：
git add skills/video-prompt-generator/
git commit -m "feat: video-prompt-generator v2.2 Phase 2 完整实施

新增功能：
- 阶段6 步骤3：真实感三重系统（4种场景处方：人物/风景/产品/动物）
- 阶段8：电影美学建议（美学研究→风格锁定→运镜规划三轮流程）
- 输出格式：真实感处方模块（中英双语，含焦点分配百分比）
- 参考手册：真实感三重系统 + 电影美学研究框架两章

向后兼容：v2.1 所有功能完整保留，新功能自动嵌入生成流程

Co-Authored-By: Claude Sonnet 4.5 <noreply@anthropic.com>"
```

---

**Step 4: 推送到远端**

```bash
cd /Users/kakarrot/Developer/skillsets
git push
```

---

## 实施总结

### 改动文件清单

| 文件 | 改动类型 | 预计新增 |
|------|---------|---------|
| `skills/video-prompt-generator/SKILL.md` | 重大扩展 | ~480行 |
| `skills/video-prompt-generator/skill.json` | 小改动 | description更新 |

### 验收标准快查

- [ ] 步骤3真实感三重系统：4种场景处方均包含材质层+光线结构+真实感焦点
- [ ] 阶段8电影美学建议：Round 1（美学选择）+ Round 2（风格锁定）+ Round 3（运镜规划）
- [ ] 阶段8支持跳过（输入C/跳过不强制）
- [ ] 输出格式"真实感处方"模块：中英双语，含焦点百分比分配
- [ ] 参考手册：真实感三重系统 + 电影美学研究框架两章
- [ ] 版本号：SKILL.md 和 skill.json 均更新至 v2.2
- [ ] 回归：v2.1 所有核心关键词保留（运动时间轴/时间状态/人物一致性等）
