---
title: 应用 AI 布道师方法论
type: 方法论
serves: 阶段1 AI原生业务定义
sources:
  - https://claude.com/blog/product-management-on-the-ai-exponential
  - https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
  - https://a16z.com/the-economic-case-for-generative-ai-and-foundation-models/
  - https://www.uxtigers.com/post/workflow-redesign
  - https://www.emcap.com/thoughts/the-ai-native-services-playbook
  - https://www.ibm.com/think/topics/ai-native
created: 2026-05-20
updated: 2026-05-20
---

# 应用 AI 布道师方法论

> APM 方法论层 reference，服务阶段 1 的「应用 AI 布道师」角色。
> **诚实声明**：这套方法论不是某一篇文章的完整原创体系，是把多个权威来源的成熟概念**重新综合命名**而成。各概念出处见下；标 `🟢 有外部出处` / `🟡 APM 综合` / `🔴 APM 自创(无外部标准)`。AI 教育落地映射均为 APM 综合，非来源原文。

## 定位

阶段 1 用第一性原理 +「从 0 设计」把客户业务**重定义为 AI 原生**。本方法论是该阶段的判断知识：怎么分辨原生与补丁、怎么找真护城河、怎么避开三大反模式。红线：**给业务/架构方向，不做生产级技术方案。**

## 1. AI 原生 vs AI 补丁 `🟢`

- **定义**：AI native = 从地基起就以 AI 为核心组件设计，而非事后把 AI「螺栓上去」当一个功能(IBM, *What Is AI Native?*)。AI wrapper = 夹在用户与基础模型之间做 prompt/调用/格式化(CRV)。
- **最硬的反补丁论据**(Anthropic, Cat Wu, *Product management on the AI exponential*)：
  > "If your product cleverly works around a model limitation, that workaround becomes unnecessary complexity when the next model drops."
  > (绕过模型缺陷的小聪明，下一代模型一出就变成多余的复杂度。)
- **判别口径**：去掉这个 AI，业务流是断掉(原生)还是照常运转、只是慢一点(补丁)?
- **教育映射 `🟡`**：给旧课堂/题海贴一个 AI 批改 = 补丁；因为「AI 能像最好的老师理解每个学生」而重设整条教学流 = 原生。

## 2. sell the work(卖结果，不卖工具) `🟢`

- AI-native 服务卖的是**交付的结果**，不是软件访问权："the customer hires you to deliver an outcome, and you're accountable"(Emergence Capital, *AI-Native Services Playbook*)。行业转向 outcome-based pricing(a16z / Bessemer；Intercom Fin 按 $0.99/解决一工单计费)。
- 注："sell the work" 确切短语无唯一首发，挂在 outcome-based 思想上，别说成某人首创。
- **教育映射 `🟡`**：教育产品卖的不是「我们有 AI 功能」，是**可衡量的 learning gains**。哈佛 RCT(*Scientific Reports* 2025)显示 AI 辅导组学习增益是课堂主动学习组的两倍以上——结果可量化，正适合 sell the work。

## 3.「从 0 设计」思想实验 `🟡`

- 框架：**「若 AI 能力天然存在，这业务从 0 会长成什么样」**，然后移除一切为「过去没有 AI」而存在的环节。
- 这是 APM 的教学框架，外部无现成的「若能力免费则从零设计」标准模型；最接近的支撑是 Cat Wu「按能力会自然到位来设计、移除为旧缺陷做的补丁」。
- 纪律：必须真跳出现有流程，**不得退化为对现状打补丁**。

## 4. 业务流驱动 `🟢`

- 实证(UX Tigers / Jakob Nielsen, *Redesigning Workflows for AI*，底层 INSEAD-HBS 515 家创业公司田野实验)：
  > "startups that redesigned end-to-end workflows around AI generated **90% more revenue** than equally equipped peers that used AI mainly to speed up individual tasks."
- **重设四动作**(可直接当检查项)：**Remove handoffs(去交接)· Parallelize variants(并行变体)· Move humans to exceptions(人退到例外)· Add evaluation loops(加评估闭环)。** 一个 AI 提案若一条都不占，大概只是局部优化。
- **教育映射 `🟡`**：重设的是**教学流**(诊断→个性化路径→即时反馈→例外才转人工老师)，不是给统一进度的旧课堂加速。

## 5. 护城河逻辑 `🟢`

- **模型不是护城河**：Marc Andreessen——"The moat is not the model. It is what you build around it.";a16z(Casado & Wang)——技术栈本身"there doesn't seem to be obvious defensibility endemic to the tech stack"。
- **真护城河**：做事产生的数据闭环 / 业务流深度集成 / 切换成本。Emergence——"A competitor can buy the same LLM, but they can't buy your loop."
- **教育映射 `🟡`**：个性化/自适应的**学情 data flywheel**——每次辅导沉淀该学生该学科的专有数据；竞品能买同一个大模型，买不走你的学情 loop。

## 6. 三大反模式

| 反模式 | 标注 | 内容与出处 |
|---|---|---|
| 上下文过载 | `🟢` | LLM 有 "attention budget"；"context rot"：token 越多，准确召回越差。好的做法是「找到能最大化目标的最小高信号 token 集」(Anthropic Applied AI team, *Effective context engineering for AI agents*)。业务层启示：别把所有信息一股脑塞给 AI。 |
| 模型当护城河 | `🟢` | 同 §5，把「我们用了大模型」当壁垒。a16z。 |
| 架构失序 | `🔴` | **APM 自创，无外部标准术语**。APM 定义：业务流没有按 AI 端到端能力重新拆解，而是沿用旧科层/旧模块边界硬套 AI，导致职责与数据流错位。需自行定义，不挂外部出处。 |

## 7. 技术边界常识(给 PM) `🟡`

- 公认常识(reference 里直接陈述即可)：幻觉风险、上下文窗口非越大越好、温度参数、RAG、成本与延迟 SLA。
- 可挂一手源的一条：上下文窗口「越长注意力越分散」→ Anthropic attention budget / context rot(见 §6)。
- 用途：PM 懂边界，才不会把不该用 AI 的需求硬塞给 AI(衔接 [真伪需求判断框架](true-false-demand.md) 的「伪 AI 需求」)。

## 在 APM 阶段 1 怎么用

| 阶段 1 步骤 | 调用本方法论 |
|---|---|
| 步骤 3「从 0 设计」 | §3 思想实验 + §4 业务流四动作 |
| 步骤 4 原生/补丁判别 | §1 判别口径 |
| 步骤 6 护城河 | §5 真护城河 + 排除「模型当护城河」 |
| 全程守门 | §6 三大反模式、§7 技术边界 |

相关：[第一性原理](first-principles.md) · [真伪需求判断框架](true-false-demand.md) · [AI 教育产品安全与边界准则](ai-edu-safety.md)
