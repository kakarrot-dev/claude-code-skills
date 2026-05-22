---
title: AI 功能产品级设计框架
type: 方法论
serves: 阶段2 需求
sources:
  - https://pair.withgoogle.com/guidebook/
  - https://www.microsoft.com/en-us/haxtoolkit/ai-guidelines/
  - https://developer.apple.com/design/human-interface-guidelines/machine-learning
  - https://www.ibm.com/design/ai/ethics/explainability/
created: 2026-05-20
updated: 2026-05-20
---

# AI 功能产品级设计框架

> APM 方法论层 reference，服务阶段 2 需求：对**产品内 AI 功能**给 PM 视角的方向、边界、交互要求。
> **红线**：PM 视角，**不做生产级技术方案**。
> 维度提炼自四大权威指南 `🟢`；**「10 维度」是 APM 自定数目** `🟡`(从 13 维超集裁剪)；AI 教育问法为 APM 综合 `🟡`。

## 四大权威来源

| 来源 | 骨架 |
|---|---|
| Google PAIR People+AI Guidebook | User Needs / Mental Models / Explainability+Trust / Feedback+Control / Errors+Graceful Failure |
| Microsoft HAX(18 条 Human-AI 准则，CHI 2019) | Initially / During / When wrong / Over time 四阶段 |
| Apple HIG — Machine Learning | inputs / outputs + feedback / mistakes / corrections |
| IBM Trustworthy AI(五支柱) | Explainability / Fairness / Robustness / Transparency / Privacy |

## 10 个维度(PM 要拍板的设计决策)

每维：**拍板什么 + 检查问题 + 出处**。

| # | 维度 | PM 拍板什么 | 出处 |
|---|---|---|---|
| 1 | 能力边界 / 心智模型 | 用户怎么知道 AI 能/不能做什么；onboarding 怎么设期望 | HAX G1；PAIR Mental Models |
| 2 | 置信度 / 不确定性 | 何时显示 confidence；何时「宁慢勿错」压住低质量建议 | HAX G2；Apple HIG ML |
| 3 | 透明度 / AI 在场标识 | 用户是否始终知道在和 AI 交互；生成内容是否标注 | IBM("Imperceptible AI is not ethical AI") |
| 4 | 可解释性 / 给理由 | 是否暴露「为什么这么做」 | HAX G11；IBM Explainability；PAIR |
| 5 | 错误与失败处理 | 区分系统局限/上下文错误/failstate；错误信息怎么写、怎么降级 | PAIR Errors+Graceful Failure；HAX G7-G10 |
| 6 | 纠错 / 接管 | 用户能否轻松编辑、撤销、覆盖；guided 优于 freeform 纠正 | HAX G9；Apple Corrections |
| 7 | 反馈闭环 | 隐式 vs 显式反馈；如何回流改进；**仅在必要时才问用户** | PAIR Feedback；Apple("make it voluntary")；HAX G15 |
| 8 | 自动化范围 vs 人类控制 | 哪些自动、哪些留人；高风险/创意/担责场景给手动兜底 | PAIR("control when high stakes")；HAX G17 |
| 9 | 数据与隐私 | 收集哪些、用户控制权、最小必要 | IBM Privacy；PAIR Data；Apple |
| 10 | 可评估性 / 定义成功 | 这个 AI 功能怎么算「成功」，用什么指标/数据评测 | PAIR User Needs+Defining Success |

> 裁剪说明：超集另有「时机/打扰」(并入 1/5)、「偏见/公平」(归 [AI 教育产品安全与边界准则](ai-edu-safety.md) 价值观维度)、「延迟时滞」(并入 7)。

## 检查问题(逐维)

- **能力边界**：第一次用，用户会以为它能做什么它其实做不到?
- **置信度**：低置信时是给建议还是不打扰?(Apple："better to be patient and become certain than to be quick and show an unhelpful suggestion")
- **透明度**：有没有任何界面让用户误以为是真人/真权威?
- **可解释**：出结果时能否一句话说清依据?
- **错误处理**：AI 失败时，用户能拿回控制权并自己行动吗?
- **纠错**：改一次要几步?会不会「越改越乱」?
- **反馈**：这个反馈请求是必要的吗?能不能用隐式信号代替?
- **自动化 vs 控制**：这一步出错代价多高?高 → 留人确认。
- **隐私**：这个数据不收会怎样?(默认最小必要)
- **可评估**：上线后用什么数看它有没有用?

## 样例(AI 教育)`🟡`

功能：**作文 AI 批改**。
- 能力边界：能给结构/逻辑/用词反馈，**不**判最终分数(分数属高代价决策 → 维度 8 留人)。
- 置信度：对拿不准的批注标「建议老师复核」。
- 透明度：每条批注标「AI 生成」。
- 错误处理：识别失败时回退到「请老师人工批改」。
- 反馈闭环：老师采纳/否决批注 = 隐式反馈，回流改进。
- 可评估：看「老师采纳率」与「学生二改后提分」。

## 输出模板

阶段 2 对每个 AI 功能产出：

```markdown
## AI 功能：<名称>
- 用户与场景：
- 真需求依据：链回真伪需求判断框架判定
- 10 维度决策：
  | 维度 | 决策 | 理由 |
  |---|---|---|
  | 能力边界 | | |
  | …（10 维）| | |
- 安全边界：链回 AI 教育产品安全与边界准则 相关维度
- 成功指标(可评估性)：
- PM 红线自检：本节是否越界给了生产级技术方案?□否
```

## 在 APM 怎么用

阶段 2 步骤 7：对每个 AI 落点走 10 维度 + 检查问题，产出上述输出模板，守 PM 红线。

相关：[真伪需求判断框架](true-false-demand.md) · [AI 教育产品安全与边界准则](ai-edu-safety.md) · [应用 AI 布道师方法论](ai-evangelist.md)
