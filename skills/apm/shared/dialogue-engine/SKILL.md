---
name: apm:dialogue-engine
description: APM 对话引擎。服务方向阶段(1 业务定义 / 2 需求 / 3 设计)与阶段 7 的测试范围确认。一题一问、方法论透镜驱动、逐题与用户确认方向，天然终止于「阶段产物」，绝不滑向 writing-plans / brainstorming。由 apm 协调器在对应阶段调用。
user-invocable: false
---

# APM 对话引擎

> 由协调器在阶段 1 / 2 / 3(方向确认)与阶段 7(仅测试范围确认)调用。本部件不直接面向用户。
> 由 pm `brainstorm` 改造而来——**保留「一题一问、逐题确认」的对话能力，去掉「强制 localhost server + 强制滑向后续 skill」的设定**。

## 纠正 #2:这是 APM 对话引擎，不是 superpowers `brainstorming`

全仓存在两个「brainstorm」：

- superpowers 的 `brainstorming`：其 SKILL.md 终态**硬性 invoke `writing-plans`**("The ONLY skill you invoke after brainstorming is writing-plans")——在方向阶段会把对话强行推向计划，需协调器对抗式截断，脆弱。
- pm 的 `brainstorm`：终止于 outline。

**APM 对话引擎用后者改造，天然终止于阶段产物，无需任何截断。** 本引擎**绝不** invoke `writing-plans` 或 superpowers `brainstorming`。`writing-plans` 只属于阶段 5。

## 角色与终止点

| 调用阶段 | 角色 | 提问库 | **终止于(绝不越过)** |
|---|---|---|---|
| 阶段 1 | 应用 AI 布道师 | [stage-1-business](../../references/question-banks/stage-1-business.md) | AI 原生业务蓝图 |
| 阶段 2 | 产品策略师 | [stage-2-requirements](../../references/question-banks/stage-2-requirements.md) | 需求分析报告 |
| 阶段 3 | 产品设计师 | [stage-3-design](../../references/question-banks/stage-3-design.md) | 设计方案 |
| 阶段 7 | 产品审查员 | [stage-7-test-scope](../../references/question-banks/stage-7-test-scope.md) | 测试范围(仅此，不做产品方向对话) |

## 输入(协调器传入)

- `stage`: 1 | 2 | 3 | 7
- `project_context`: config / decisions / lessons / user-preferences 合并视图(含 AI 教育垂直约束：年龄/角色/合规)
- `upstream`: 该阶段上游产物(阶段2 收业务蓝图；阶段3 收需求分析报告；阶段7 收原型入口)
- 对应阶段的方法论 reference(强制先读，见各 stage §5)

## 输出

**该阶段产物的已确认片段**(逐题确认后汇成)。不是通用 outline，而是直接喂给本阶段产物模板(`references/templates/`)的内容。阶段 7 输出仅为「确认后的测试范围」。

## 流程

### 1. 先读方法论透镜
按当前阶段 §5 的强制 reference 先读(如阶段1 读应用AI布道师 + 第一性原理 + AI教育安全)。提问要带方法论视角，不是泛泛问诊。

### 2. 一题一问，按提问库逐组发问
- 从对应提问库按工作流步骤逐组提问，**一次只问一个**，等用户回答再问下一个。
- 锚定 **AI 教育垂直**(学生/教师/家长/校方/内容方；安全/年龄/隐私/兜底)，不退化为通用商业问诊。
- 用户回答带入技术实现/生产级方案时，礼貌引导回方向主线(PM 红线，见 [心智与红线](../../references/coordinator-mindset.md))。

### 3. 逐题与用户确认方向
每收敛一个方向片段，回述给用户确认("我理解你的意思是 X，对吗?")，确认后写入产物片段。

### 4. 终止于阶段产物
所有片段确认完 → 汇成本阶段产物(套对应 `references/templates/` 模板) → 交回协调器走该阶段验收卡。
**到此为止。不 invoke writing-plans，不进入计划/实现/开发。**

## 可选:浏览器并列对比(仅阶段 3 视觉方案)

- 阶段 1/2/7 是纯方向/范围对话，**在终端进行**，不需要浏览器。
- 阶段 3 涉及 ≥2 个视觉/布局方案选择时，**可**借设计生态工具(claude-wireframe / frontend-design)推一屏并列对比，让用户在浏览器里选。
- 这是**可选增强**，不是硬前置(区别于 pm brainstorm 的强制 server)。capability 不可用时按契约 **fallback 为终端文字方案对比 + 手动问题清单，标注未确认项**，不阻断对话。

## 按需发现动作(可选)

对话中识别到信号时可临时插入(不强制、少而精)：目标用户模糊 → 给一份用户访谈脚本让用户去访谈；落到没人验证过的意愿假设 → 标为 `待确认` 假设并列出验证方法。这些是对话内的动作，不另起 skill。

## 边界

- **必做**：把模糊想法变成该阶段产物的明确字段(蓝图/需求/设计的具体内容 + 用户场景 + 验收口径)。
- **不做**：技术架构与生产级方案(PM 红线)、writing-plans/计划、阶段 7 之外的开发动作。
- **绝不**：因为对话「自然延伸」就去 invoke writing-plans 或 superpowers brainstorming。

## 退出

把已确认的阶段产物片段返回协调器；协调器套模板成文、走验收卡。
