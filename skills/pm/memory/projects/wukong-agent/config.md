# wukong-agent 项目配置

## 项目基本信息

- **项目名称**: wukong-agent（悟空 · Telegram 个人智能体）
- **描述**: 具备自学习能力的 AI 个人智能体，跨 Telegram / 飞书 / 企业微信多通道，含后台管理 Dashboard
- **代码仓库**: /Users/kk/Development/ai_agi
- **git remote**: git@github.com:kakarrot0109/AI_agi.git
- **项目定位**: 多 IM 通道 + 记忆驱动 + 动态 LLM 路由的个人 AI 助手

## 技术栈

- **语言**: Python 3.12+
- **数据库**: MongoDB 7.0（Motor 异步驱动）
- **LLM**: OpenAI + Anthropic 双通道，动态路由 + failover
- **IM 通道**:
  - Telegram（`src/gateway/bot.py`）— 主通道
  - 飞书 / Lark（`src/gateway/lark_bot.py`）
  - 企业微信（`src/integrations/wecom_client.py`）
- **后台**: `src/web/dashboard.py` + Tailwind + Alpine.js + Chart.js 前端
- **部署**: Docker Compose
- **Lint/Test**: ruff + pytest（asyncio_mode=auto）

## 架构（7 层）

```
感知层 Gateway     → src/gateway/        IM 事件解析、媒体处理
对话层 Conversation → src/conversation/   意图提取、Prompt 构建、上下文
认知层 Agent Core  → src/agent/          LLM 路由、模型选择、failover
学习层 Skill Builder → skills/            技能自发现与自注册
执行层 Runtime     → src/runtime/        会话管理、消息合并、统一处理循环
记忆层 Memory      → src/memory/         短期/长期/情景/能力 四类记忆
安全层 Security    → src/security/       认证、凭据加密、风险评估、审计
```

入口：`src/runtime/loop.py` (qinghai_loop)

## 目录结构

```
src/
├── config/          # Pydantic Settings
├── db/              # MongoDB 连接与迁移
├── security/        # 认证、加密、凭据、风险评估、审计
├── gateway/         # Telegram / Lark Bot、Event、媒体、commands/
├── integrations/    # 企业微信等外部集成
├── conversation/    # 上下文、Prompt、策略
├── agent/           # LLM 客户端（多供应商）
├── runtime/         # Agent Loop、Session、Trigger、消息合并
├── memory/          # 短期/长期/情景/能力
├── learning/        # 学习层
├── scheduler/       # 定时任务
├── web/             # Dashboard 管理后台
└── main.py
tests/               # 镜像 src/ 结构
skills/
├── builtin/         # 内置技能（含 wecom_tools）
└── learned/         # 自学习技能（agent_reach / doc_converter）
docs/
├── superpowers/     # plans / specs / reviews（本次审查目标路径）
└── 审查报告-*.md    # 历史审查报告
```

## 分支策略

- **主分支**: main（直接提交 / PR 合并）
- **当前状态**: 已有较多未提交的 docs 与 skills/learned 目录变更

## 文档输出路径

- **产品审查报告**: `docs/superpowers/reviews/YYYY-MM-DD-<topic>.md`
- **需求/设计规格**: `docs/superpowers/specs/`
- **实施计划**: `docs/superpowers/plans/`
- **旧版审查报告**: `docs/审查报告-*.md`（保留，不再新增）

## 审查关注点

1. **多 IM 通道体验一致性** — TG / 飞书 / 企微 的交互差异与收敛
2. **记忆层对行为的真实驱动** — 避免记忆"写了没读"、"读了没用"
3. **LLM 路由与 failover 的可观测性** — 模型降级对用户感知
4. **安全层拦截效果** — 凭据加密、风险评估是否在 LLM 调用前生效
5. **Dashboard 管理端** — 运营/调试场景是否真正可用
6. **Skills 自发现** — 内置 vs 自学习技能的边界与注册机制

## 已有参考资料

- `docs/审查报告-悟空整体-2026-04-15.md` — 上轮全量审查，可对照本次进展
- `docs/superpowers/plans/2026-04-15-telegram-slash-commands.md`
- `docs/superpowers/plans/2026-04-15-wukong-product-review-fixes.md`
- `docs/superpowers/plans/2026-04-17-health-monitor.md`
- `docs/superpowers/specs/2026-04-15-telegram-slash-commands-design.md`
- `docs/superpowers/specs/2026-04-17-health-monitor-design.md`

## 环境变量（必需）

- `TELEGRAM_BOT_TOKEN`
- `ALLOWED_USER_IDS`（逗号分隔）
- `MONGODB_URI`
- `ENCRYPTION_KEY`（64 位 hex, AES-256-GCM）

---
*创建：2026-04-17*
