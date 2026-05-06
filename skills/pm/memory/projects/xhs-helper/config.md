# 项目配置：XHS Helper

## 基本信息
- **项目名称：** XHS Helper（小红书数据助手）
- **项目描述：** Chrome 扩展，用于采集和导出小红书平台的笔记、账号、搜索下拉词数据
- **仓库地址：** git@gitlab.e-idear.com:Kakarrot/xhs_helper.git
- **本地路径：** /Users/kk/Development/xhs_extension

## 技术栈
- **平台：** Chrome Extension Manifest V3
- **语言：** 原生 JavaScript（无构建工具）
- **样式：** 原生 CSS
- **依赖库：** JSZip 3.10.1（ZIP 打包）
- **Chrome APIs：** runtime, storage, downloads, activeTab

## 目录结构
```
├── background/          # Service Worker（数据管理）
├── content/             # Content Scripts（页面拦截 + 数据提取）
│   ├── interceptor.js   # API 拦截 + SSR 数据提取
│   └── extractor.js     # 数据解析 + 存储
├── popup/               # 弹窗 UI（展示 + 导出）
│   ├── popup.html/js/css
│   └── save-manager.js  # 导出核心模块
├── lib/                 # 第三方库
├── icons/               # 扩展图标
├── utils/               # 工具函数（待使用）
└── docs/                # 设计文档和实现计划
```

## 架构模式
三层数据流：
1. **Page Main World** (`interceptor.js`) → 拦截 API / 提取 SSR
2. **Content Script** (`extractor.js`) → 接收数据 → Chrome Storage
3. **Service Worker** (`service-worker.js`) → 数据聚合
4. **Popup UI** (`popup.js` + `save-manager.js`) → 展示 + 导出

## 分支策略
- **主分支：** main（单分支线性开发）

## 文档路径
- **设计文档：** docs/superpowers/specs/
- **实现计划：** docs/superpowers/plans/
- **需求文档：** docs/（默认输出位置）

## 核心功能
1. **笔记 Tab** — 采集笔记详情、互动数据、评论
2. **账号 Tab** — 采集用户资料、粉丝数据、作品列表
3. **下拉词 Tab** — 采集搜索建议词、自动衍生、去重
4. **保存到本地** — ZIP 导出（JSON + Markdown + 图片）
5. **使用到** — 数据发送到不同场景（笔记复刻、选题调研等）

---
*创建时间：2025-07-11*
