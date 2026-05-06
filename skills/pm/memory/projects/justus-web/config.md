# justus-web 项目配置

## 基本信息

| 项 | 值 |
|---|---|
| **项目名称** | justus-web |
| **项目描述** | 多租户 SaaS 管理后台 |
| **代码仓库** | gitlab.e-idear.com:enginer/justus-web |
| **项目定位** | Web 端（桌面优先） |

## 技术栈

| 层级 | 技术 | 说明 |
|-----|------|------|
| 构建工具 | pnpm + Turborepo | Monorepo 管理 |
| 前端框架 | Vue 3.5+（主应用）/ React 19（web-admin） | 双框架共存 |
| UI 组件库 | @shared/ui (Lit + Web Components) | 自研跨框架组件库 |
| 状态管理 | @shared/store (Nanostores) | 跨框架状态管理 |
| 微前端 | @shared/mfe (wujie) | 微前端架构 |
| 样式方案 | Tailwind CSS + UnoCSS | 原子化 CSS |
| 类型系统 | TypeScript 5.7+ | 严格模式 |
| 图表 | Recharts (React) | 数据可视化 |

## 目录结构

```
justus-web/
├── apps/
│   └── web-admin/          # React 19 管理后台主应用
│       ├── api/            # API 接口层
│       ├── components/     # 公共组件
│       ├── shared/         # 共享模块
│       ├── views/          # 页面视图
│       └── utils/          # 工具函数
├── packages/
│   ├── ui/                 # Web Components 组件库
│   ├── ui-docs/            # VitePress 组件文档
│   ├── store/              # 跨框架状态管理
│   ├── mfe/                # 微前端封装
│   ├── @core/              # 核心模块
│   ├── constants/          # 常量定义
│   ├── styles/             # 样式包
│   ├── types/              # 类型定义
│   └── utils/              # 工具包
└── docs/
    └── superpowers/
        └── specs/          # 产品设计文档
```

## 分支策略

| 分支 | 用途 |
|------|------|
| `master` | 主分支（生产） |
| `v2/dev` | 当前 v2 开发分支 |
| `dev` | 开发分支 |
| `feat/*` | 功能分支 |

## 文档输出路径

- **需求文档**: `docs/superpowers/specs/`
- **审查报告**: `docs/superpowers/specs/`
- **设计文档**: `docs/superpowers/specs/`

## 竞品参考

- 暂无

## 组件使用优先级

1. **@shared/ui** (`ln-*` 组件) — 最高优先级
2. **@vben/common-ui** — 次优先级
3. **Ant Design Vue** (`a-*`) — 仅在前两者无法满足时使用

---
*创建时间：2025-07-18*
