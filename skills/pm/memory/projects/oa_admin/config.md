# 项目配置：oa_admin

> 由 PM skill 首次使用时生成，可手动编辑。

## 基本信息

| 项 | 值 |
|---|---|
| 项目名称 | oa_admin |
| 项目描述 | OA 管理后台可视化面板 Demo |
| 代码仓库 | `/Users/kakarrot/Developer/oa_admin` |
| Git Remote | `git@gitlab.e-idear.com:Kakarrot/oa_admin.git` |
| 项目类型 | Web Demo 原型 |

## 技术栈

| 项 | 值 |
|---|---|
| 构建工具 | Vite 7 |
| 框架 | React 19 + TypeScript 5.9 |
| 样式方案 | Tailwind CSS 4 |
| 路由 | React Router 7 |
| 图表 | Recharts 3 |
| 图标 | Lucide React |
| 数据 | 纯前端 Mock JSON，无后端 |

## 目录结构

| 项 | 路径 |
|---|---|
| 页面目录 | `src/pages/` |
| 组件目录 | `src/components/` |
| 布局组件 | `src/components/layout/` |
| UI 组件 | `src/components/ui/` |
| Mock 数据 | `src/data/` |
| 类型定义 | `src/types/` |

## 已完成页面

| 路由 | 页面 | 描述 |
|---|---|---|
| `/` | Dashboard | 总览仪表盘（指标卡片、雷达图、时间线、趋势图） |
| `/employees` | Employees | 员工画像列表（卡片/表格视图切换、部门筛选） |
| `/employees/:id` | EmployeeDetail | 员工详情（产出指标、情绪趋势、AI 叙事、对话摘要） |
| `/departments` | Departments | 部门视图（通用部门+开发部门扩展：看板、甘特图、Bug） |
| `/decisions` | AIDecisions | AI 决策中心（待审批/已执行/已驳回筛选、交互操作） |

## 分支策略

| 项 | 值 |
|---|---|
| 主分支 | main |

## 文档输出

| 项 | 路径 |
|---|---|
| 实施计划 | `docs/plans/` |
| 设计文档 | `docs/plans/2026-03-07-oa-admin-design.md` |
| 实施计划 | `docs/plans/2026-03-07-oa-admin-implementation.md` |

## 设计规范

| 项 | 值 |
|---|---|
| 风格 | 现代 SaaS（Linear/Notion 调性） |
| 底色 | slate 系 |
| 强调色 | indigo/violet |
| 圆角 | rounded-xl |
| 阴影 | shadow-sm，hover shadow-md |
| 间距 | p-4 ~ p-6 |
| 字体 | text-sm 正文，text-xs 辅助，text-2xl 数字 |

## 业务逻辑

**产品定位：** AI 驱动的 OA 员工管理系统，管理员视角

**核心链路：**
1. 管理员配置 AI 助理提示词 → 定义 AI 与员工的互动方式
2. AI 助理与员工日常对话 → 采集互动数据
3. 系统整合多维数据源：AI 对话记录 + GitLab 提交 + 飞书文档知识库
4. AI 综合分析 → 生成员工状态画像（产出评估、情绪/状态判断、异常预警）
5. 管理员看板查看 → 审批 AI 建议 / 做管理决策

**数据源：**
- AI 与员工的对话记录
- GitLab 代码提交记录
- 飞书文档知识库活跃度

**待建设模块：**
- AI 助理提示词配置页
- 员工-AI 互动记录查看
- GitLab 集成数据展示
- 飞书知识库索引

## 项目定位

- Web-only Demo 原型，验证业务逻辑和页面展示
- 纯前端 Mock 数据，无真实后端
- 侧边栏布局，SaaS 风格

---
*创建时间：2026-03-07*
*更新时间：2026-03-07 - 补充业务逻辑和待建设模块*
