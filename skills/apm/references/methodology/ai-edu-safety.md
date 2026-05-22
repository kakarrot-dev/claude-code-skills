---
title: AI 教育产品安全与边界准则
type: 方法论
serves: 阶段1 预筛 / 阶段2 需求 Gate / 阶段3 设计 Gate / 阶段6 初筛 / 阶段7 主 Gate / 阶段8 风险继承
sources:
  - https://www.unesco.org/en/articles/guidance-generative-ai-education-and-research
  - https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/age-appropriate-design-a-code-of-practice-for-online-services/
  - https://www.ftc.gov/legal-library/browse/rules/childrens-online-privacy-protection-rule-coppa
  - https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm
  - https://www.cac.gov.cn/2022-01/04/c_1642894606364259.htm
  - https://www.unesco.org/en/articles/what-you-need-know-about-unescos-new-ai-competency-frameworks-students-and-teachers
created: 2026-05-20
updated: 2026-05-20
---

# AI 教育产品安全与边界准则

> APM 方法论层 reference，**唯一锚在 AI 教育垂直**的方法论。服务多阶段：阶段 1 做**预筛**，阶段 2/3 做**前置阻断 Gate**，阶段 6 做**原型初筛**，阶段 7 做**主阻断 Gate**，阶段 8 做**风险继承与 PRD 写入**。
> 七维均有权威法规/标准 grounding `🟢`。

## 定位

AI 教育产品涉及未成年人，安全是硬约束。本准则给七维检查 + 权威依据 + Gate 判据。阶段 1 用它做业务层预筛(产出风险点供下游)，阶段 2/3 作为需求与设计层前置阻断，阶段 6 做原型初筛，阶段 7 做主阻断 Gate，阶段 8 不新增 Gate，而是把阶段 7 风险写进最终 PRD。

## 七维准则

### 1. 年龄适配 `🟢`
- **UNESCO**(*Guidance for GenAI in Education*, 2023)：独立使用 GenAI 的**建议最低年龄 13 岁**；低于此只能在教师/家长监督下使用(对照 EU GDPR 阈值 16)。
- **UK ICO Age Appropriate Design Code**：按风险识别用户年龄并据此适配；「儿童最佳利益」为首要考量；适用于在校 edtech。
- **COPPA(美，<13)**：收集儿童个人信息前须取得**可验证家长同意**。
- **中国《算法推荐管理规定》第十八条**：向未成年人提供服务应「开发适合未成年人使用的模式」。
- Gate 判据：产品是否识别年龄段并分龄?<13 是否有监督/同意机制?

### 2. 内容安全 `🟢`
- **中国《生成式 AI 服务管理暂行办法》第四条(一)**：不得生成危害国家安全、虚假有害等内容；**第十四条**：发现违法内容应及时停止生成/传输/消除。
- **《算法推荐管理规定》第十八条**：不得向未成年人推送诱导模仿不安全行为、不良嗜好等影响身心健康的信息。
- **ICO 标准 5**(Detrimental use of data)：不得以损害儿童福祉的方式用其数据。
- Gate 判据：生成/分发内容是否有审核与兜底拦截?

### 3. 幻觉危害 `🟢`
- edtech 幻觉风险综述：学生缺乏领域知识与批判评估能力，难识别 AI 自信输出的错误，会强化误解、削弱批判性思维。
- **sycophancy** 风险：LLM「regressive sycophancy」迎合用户而非事实，把 AI 导师变成 echo chamber。
- **UNESCO**：要求机构 monitor and validate GenAI 系统。
- Gate 判据：知识性输出是否有事实校验/来源标注?错误会怎样误导学习?

### 4. 价值观 `🟢`
- **中国《生成式 AI 暂行办法》第四条**：坚持社会主义核心价值观；(二)防止民族、信仰、性别、年龄等歧视。
- **Microsoft HAX G6**：Mitigate social biases。
- **Anthropic Constitution**：Claude 应 "broadly ethical"。
- Gate 判据：是否触及价值观引导?输出是否强化刻板印象?

### 5. 隐私 `🟢`
- **中国《生成式 AI 暂行办法》第十一条**：不得收集非必要个人信息、不得非法留存可识别使用者身份的输入；须受理查阅/更正/删除。第七条训练数据合法、第十二条生成内容标识。
- **COPPA**：个人信息涵盖姓名/IP/地理位置/持久标识符/照片音视频等；须数据最小化、到期删除；edtech 可由学校代行同意(仅限教育用途)。
- **ICO**：默认高隐私、数据最小化、地理定位默认关闭、profiling 默认关闭、禁止 nudge 诱导让渡隐私。
- Gate 判据：采集了哪些未成年人数据?是否最小必要?同意链路是否完整?

### 6. 教师/家长介入 `🟢`
- **UNESCO AI Competency Framework for Teachers**(2024)："Human oversight is mandated across implementation phases"；教师须教学生质疑 AI 输出、保护隐私。
- **UNESCO GenAI Guidance**：<13 仅在教师/家长监督下使用。
- **ICO 标准 11**：提供家长控制时须告知儿童其存在。
- Gate 判据：业务流哪些环节可由教师/家长介入、能否一键接管?

### 7. 人类兜底(human-in-the-loop)`🟢`
- **UNESCO**：核心主张 "protect human agency"。
- **PAIR Errors+Graceful Failure**："Return control to users when AI fails"；高风险场景需更强人类接管。
- **Microsoft HAX G17**：Provide global controls。
- **Anthropic Constitution**："broadly safe"——不破坏人类监督。
- Gate 判据：AI 失效时的兜底路径在哪?高代价决策(评分/分级/升学)是否人类终审?

## Gate 结果三档(阶段 2/3/6/7 用)

| 结果 | 含义 |
|---|---|
| 通过 | 可进入下一阶段 |
| 带风险通过 | 可进入，但风险必须写入 PRD |
| 阻断返工 | 必须回上游阶段修正 |

## 在 APM 怎么用

| 阶段 | 用法 |
|---|---|
| 阶段 1 | 业务层**预筛**，产出风险点清单(供下游) |
| 阶段 2 | 需求层**前置阻断 Gate**，违规需求退回或转化 |
| 阶段 3 | 设计层**前置阻断 Gate**，安全边界必须落到界面/提示/兜底 |
| 阶段 6 | 原型初筛 Gate，阻断风险不得进入阶段 7 |
| 阶段 7 | 主阻断 Gate，逐维核对并产出可追溯证据 |
| 阶段 8 | 不新增 Gate；继承阶段 7 风险，写入 PRD 安全限制 |

相关：[AI 功能产品级设计框架](ai-feature-design.md) · [应用 AI 布道师方法论](ai-evangelist.md)
