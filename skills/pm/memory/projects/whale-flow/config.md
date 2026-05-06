# whale-flow（鲸量账号管理系统）项目配置

## 项目基本信息

- **项目名称**：whale-flow / jl-account-manager
- **项目描述**：鲸量账号管理系统 Monorepo —— 桌面端账号管理 + AI Agent 自动化（小红书内容生产链路）
- **仓库路径**：`/Users/kk/Development/whale-flow`
- **Git 远端**：`git@gitlab.e-idear.com:root/whale-flow.git`
- **项目定位**：Electron 桌面端（client）+ React Web 后台（admin）+ Go 服务端 + Python AI Runtime（hermes-runner）+ VitePress 文档站

## 技术栈

### packages/client（本轮主战场 · Electron 桌面应用）

| 维度 | 技术 |
|---|---|
| 框架 | React 19 + Electron 28 |
| 构建 | Vite 7（renderer）+ electron-builder |
| 样式 | Tailwind CSS 4 |
| 状态管理 | Zustand 5 |
| UI 库 | Lucide React（图标）+ Sonner（Toast）+ @dnd-kit（拖拽） |
| 本地存储 | NeDB 1.8（main 进程，三表：sop / run / run-event） |
| IPC | preload bridge（不允许直接 window.require） |

### packages/admin（本轮不动）

- React 18 + React Router 6 + Vite 6 + Tailwind 3 + Framer Motion + Recharts

### packages/server / hermes-runner

- Go HTTP server
- Python hermes-runner：agent_loop + tool_registry，NDJSON 与 main 进程通信

## 目录结构

### "自动化"模块完整路径

> **路径已搬迁**：dzw_demo 重构后渲染层模块从 `features/agent-workbench-v3/` 搬到了 `modules/automation/`（写 plan/查代码时务必用新路径，旧路径已不存在）。

```
packages/client/src/renderer/src/modules/automation/
├── AutomationModule.tsx           # 模块入口（view 路由）
├── AutomationHome.tsx             # 列表页（W1 重构为 进行中/待运行/已完成 三段行列表）
├── CreateStrategyView.tsx         # 新建/编辑页（三段式：元数据 + Markdown SOP + 执行设置）
├── StrategyExecutionSettings.tsx  # 执行设置面板（手动/定时/事件 + 进阶折叠）
├── PlanStepList.tsx               # 步骤列表（StageBlock 复用，左边框样式）
├── PlanConfirmDialog.tsx          # 运行确认弹窗
├── RunDetailView.tsx              # 执行详情主页面
├── RunStream.tsx                  # 事件流（Stage 聚合 + Claude Code 风格 + HITL inline yes/no）
├── RunResultPanel.tsx             # 终态结果区
├── StageBlock.tsx                 # 阶段统一组件（PlanStepList/RunStream/RunResultPanel 三处复用）
├── run-status.ts                  # RUN_STATUS_META + STATUS_DOT_COLOR/STATUS_LABEL 常量
├── automation-mock.ts             # mock 数据（EXAMPLE_STRATEGIES 等）
└── automation-tools.ts            # AUTOMATION_TOOLS 工具注册表（@ 触发补全）

packages/client/src/main/modules/automation/   # main 进程 IPC + hermes 子进程托管
packages/client/src/main/modules/storage/      # NeDB 三表 + builtin-sop-seeds
packages/hermes-runner/src/automation/         # Python agent loop + tool registry
```

### 文档输出路径

| 类型 | 路径 |
|---|---|
| 需求文档 | `docs/requirements/` |
| 实施计划 | `docs/plans/` |
| 概览/架构 | `docs/overview/` |
| 原型设计 | `docs/plans/`（与实施计划同目录） |

## 分支策略

| 分支 | 用途 |
|---|---|
| `main` | 主分支 |
| `demo_dzw` | **本轮工作分支** —— 产品 Demo 原型，已落地 Phase 1~4 自动化模块端到端能力 |
| `zhp_dev` / `tgq-1` / `xhs-client` | 其他成员的 feature 分支 |

## 现有功能基线（dzw_demo 分支已具备）

- **agent_loop**：Python hermes-runner，工具调度 + LLM 调用循环
- **SOP 编辑器**：Markdown 编辑器 + Live Preview + 工具补全（@ 触发）+ 拖拽 .md/.txt
- **执行设置**：手动/定时/事件三种触发方式 + 进阶折叠（超时/HITL/重试/通知/runtime variables）
- **运行时**：cancel 信号、run event 持久化、real-store 接通真实数据
- **HITL**：hitl.await-confirm 协议；UI 层固定 yes/no 两按钮（W4 简化），底层多 options 仍兼容
- **内置 SOP**：选题调研、多工具调研
- **执行过程**：Claude Code 风格事件流（Stage 聚合 + ● 状态点 + ▾ 折叠）+ StageBlock 统一组件
- **列表入口**：AutomationHome 三段分组（进行中 / 待运行 / 已完成）+ 行列表（每行 ● + 策略名 + 关键信息）

## 开发约束（来自 AGENTS.md）

- 默认中文沟通
- 修改前先读相关代码，最小可行改动
- Electron 渲染层禁止直接 `window.require` / 顶层依赖 Electron 全局
- commit message 中文，格式 `类型(范围): 简述`
- 不顺手扩大修改范围

## 当前阶段

dzw_demo 分支已完成多轮迭代：W1-W3 重设计（双栏 / StageBlock / Claude Code RunStream / 新建页三段式）+ 2026-05-02 自动化模块视觉简化 W0-W4。下一阶段方向待用户驱动。
