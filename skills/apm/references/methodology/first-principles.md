---
title: 第一性原理
type: 方法论
serves: 阶段1 AI原生业务定义 / 阶段2 需求
sources:
  - https://jamesclear.com/first-principles
  - https://fs.blog/first-principles/
  - https://productled.com/blog/first-principles-product-management-and-product-led-growth-strategy
created: 2026-05-20
updated: 2026-05-20
---

# 第一性原理

> APM 方法论层 reference，服务阶段 1 与阶段 2：把业务/需求**剥到根问题**，再重组。
> 概念有经典出处 `🟢`；AI 教育落地映射为 APM 综合 `🟡`。

## 定位

阶段 1 用它把客户业务剥到根问题(再用「从 0 设计」重组)；阶段 2 用它把原始诉求剥到底层动机(再判真伪需求)。核心：**把绝对为真的事实，与沿袭来的假设分开。**

## 1. 是什么 `🟢`

- 亚里士多德：第一性原理是 "the first basis from which a thing is known"——认识一个事物**不能再被进一步演绎**的最初基础(James Clear / fs.blog)。
- 本质："separating what we know is absolutely true from anything that is an assumption"。

## 2. 第一性原理 vs 类比推理 `🟢`

- **类比推理**：沿现有形态向前推，"people live life by analogy"，省力但受限(拉杆箱直到近代才加轮子，尽管轮子早已存在)。
- **第一性原理**：聚焦功能与基本构件，允许激进创新。口号：**"Optimize the function. Ignore the form."**
- Musk 实证：成品火箭报价 ~6500 万美元，拆到原材料后材料成本仅占售价约 **2%**，SpaceX 自造把发射成本降近 10 倍；电池业界假设 ~$600/kWh，拆到伦敦金属交易所原材料只需 ~$80/kWh。

## 3. 操作工具 `🟢`

确立第一性原理的两种标准方法(fs.blog)：

- **Five Whys**：连问五次「为什么」，一层层剥到根问题——这就是「剥到根问题」的标准工具。
- **苏格拉底六问**：澄清思考 → 挑战假设 → 找证据 → 换视角 → 看后果 → 反问原问题。

用于产品的三阶段(ProductLed)：

1. **识别问题**：想清用户的 current state 与 desired state。
2. **拆解问题**：摆脱类比思维、不为虚荣指标解题；"Problem observations need to be backed by accurate data"。
3. **构建并验证**：基于事实造解法、测试假设。

## 4. AI 教育落地映射 `🟡`

- 根问题不是「做个 AI 老师」，而是**「学生为什么学不会」**——拆到底层(注意力、即时反馈、个性化路径、动机)，再问 AI 是否是该构件的最优解。
- Five Whys 示例：「想要 AI 批改作文」→ 为什么?老师批改慢 → 为什么慢?一人对几十个学生 → 为什么必须一人对几十个?…… 真问题可能是「反馈不及时」，而非「需要 AI 批改」。
- 守门：剥到根问题后，常会发现某些诉求是 [伪需求或伪 AI 需求](true-false-demand.md)。

## 在 APM 怎么用

| 阶段 | 用法 |
|---|---|
| 阶段 1 步骤 2 | 把业务剥到根问题，喂给 [「从 0 设计」](ai-evangelist.md) |
| 阶段 2 | 把原始诉求剥到底层动机，喂给真伪需求判别 |

相关：[应用 AI 布道师方法论](ai-evangelist.md) · [真伪需求判断框架](true-false-demand.md)
