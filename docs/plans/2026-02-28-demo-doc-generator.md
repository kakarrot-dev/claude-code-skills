# Demo Doc Generator 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 创建一个通用型 Claude Code Skill，对任何本地前端页面自动探测、分层截图，并生成产品文档和用户操作说明。

**Architecture:** 主入口 + 3 个子 skill（capture / product-spec / user-guide），与 xiaohongshu-replicator 模式一致。截图通过 Playwright Python 脚本执行，Claude 负责智能分析和文档生成。子 skill 不通过 Skill tool 嵌套调用，而是直接读取对应 SKILL.md 就地执行。

**Tech Stack:** Python Playwright（截图）、Claude Code Skill（文档生成）、Mermaid（流程图）

---

### Task 1: 创建项目骨架和主入口配置

**Files:**
- Create: `skills/demo-doc-generator/skill.json`
- Create: `skills/demo-doc-generator/capture/skill.json`
- Create: `skills/demo-doc-generator/product-spec/skill.json`
- Create: `skills/demo-doc-generator/user-guide/skill.json`

**Step 1: 创建主入口 skill.json**

```json
{
  "name": "demo-doc-generator",
  "description": "前端Demo文档生成器（主入口），页面探测 → 分层截图 → 产品文档 + 用户操作说明，可对任何 localhost 前端页面使用"
}
```

保存到 `skills/demo-doc-generator/skill.json`

**Step 2: 创建三个子 skill 的 skill.json**

capture/skill.json:
```json
{
  "name": "demo-doc-generator:capture",
  "description": "页面探测与分层截图：访问本地页面 → 识别可交互元素 → 智能分组 → 分层截图 → 输出 manifest.json"
}
```

product-spec/skill.json:
```json
{
  "name": "demo-doc-generator:product-spec",
  "description": "产品文档生成：基于截图和 manifest.json 生成面向团队的产品规格文档，含业务流程图和数据流转图"
}
```

user-guide/skill.json:
```json
{
  "name": "demo-doc-generator:user-guide",
  "description": "用户操作说明生成：基于截图和 manifest.json 生成面向终端用户的 Step by Step 操作手册"
}
```

**Step 3: 提交**

```bash
cd /Users/kakarrot/Developer/skillsets
git add skills/demo-doc-generator/
git commit -m "feat: add demo-doc-generator skill skeleton"
```

---

### Task 2: 编写 Playwright 截图脚本

**Files:**
- Create: `skills/demo-doc-generator/capture/scripts/capture.py`
- Create: `skills/demo-doc-generator/capture/scripts/requirements.txt`

**Step 1: 创建 requirements.txt**

```
playwright>=1.40.0
```

保存到 `skills/demo-doc-generator/capture/scripts/requirements.txt`

**Step 2: 编写 capture.py 脚本**

脚本需要支持两个模式：
- `discover` 模式：加载页面，提取所有可交互元素的 DOM 信息，输出 JSON
- `capture` 模式：根据截图计划 JSON 执行截图，输出截图文件 + manifest.json

```python
#!/usr/bin/env python3
"""
Demo Doc Generator - Playwright 截图脚本

用法:
  # 模式 1: 探测页面元素
  python capture.py discover --url http://localhost:3000 --output ./discovery.json

  # 模式 2: 执行截图计划
  python capture.py capture --url http://localhost:3000 --plan ./plan.json --output ./screenshots --viewport 1440x900
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout


# ── 探测模式 ────────────────────────────────────────────

def discover_elements(page):
    """提取页面上所有可交互元素的信息"""
    elements = page.evaluate("""() => {
        const interactiveSelectors = [
            'a[href]',
            'button',
            'input',
            'textarea',
            'select',
            '[role="button"]',
            '[role="link"]',
            '[role="tab"]',
            '[role="menuitem"]',
            '[role="checkbox"]',
            '[role="radio"]',
            '[role="switch"]',
            '[onclick]',
            '[tabindex]',
            'details > summary',
            'label[for]'
        ];

        const results = [];
        const seen = new Set();

        for (const selector of interactiveSelectors) {
            const nodes = document.querySelectorAll(selector);
            for (const node of nodes) {
                // 跳过隐藏元素
                const rect = node.getBoundingClientRect();
                if (rect.width === 0 || rect.height === 0) continue;
                const style = window.getComputedStyle(node);
                if (style.display === 'none' || style.visibility === 'hidden') continue;

                // 去重
                const key = `${node.tagName}_${rect.x}_${rect.y}_${rect.width}_${rect.height}`;
                if (seen.has(key)) continue;
                seen.add(key);

                // 生成唯一选择器
                const genSelector = (el) => {
                    if (el.id) return `#${el.id}`;
                    if (el.getAttribute('data-testid')) return `[data-testid="${el.getAttribute('data-testid')}"]`;
                    if (el.getAttribute('name')) return `${el.tagName.toLowerCase()}[name="${el.getAttribute('name')}"]`;

                    let path = el.tagName.toLowerCase();
                    if (el.className && typeof el.className === 'string') {
                        const cls = el.className.trim().split(/\\s+/).slice(0, 2).join('.');
                        if (cls) path += '.' + cls;
                    }
                    return path;
                };

                // 判断交互类型
                const getInteractionType = (el) => {
                    const tag = el.tagName.toLowerCase();
                    const type = (el.getAttribute('type') || '').toLowerCase();
                    const role = (el.getAttribute('role') || '').toLowerCase();

                    if (tag === 'a') return 'navigate';
                    if (tag === 'input' && ['checkbox', 'radio'].includes(type)) return 'toggle';
                    if (tag === 'input' || tag === 'textarea') return 'input';
                    if (tag === 'select') return 'select';
                    if (role === 'tab') return 'switch';
                    if (role === 'switch' || role === 'checkbox') return 'toggle';
                    if (tag === 'button' || role === 'button') return 'click';
                    if (tag === 'details' || tag === 'summary') return 'expand';
                    return 'click';
                };

                // 推断所属区域
                const getRegion = (el) => {
                    const landmarks = ['header', 'nav', 'main', 'aside', 'footer', 'form', 'dialog'];
                    let parent = el;
                    while (parent && parent !== document.body) {
                        const tag = parent.tagName.toLowerCase();
                        const role = (parent.getAttribute('role') || '').toLowerCase();
                        const ariaLabel = parent.getAttribute('aria-label') || '';
                        const id = parent.id || '';

                        if (landmarks.includes(tag) || landmarks.includes(role)) {
                            return ariaLabel || id || role || tag;
                        }
                        if (parent.getAttribute('data-section') || parent.getAttribute('data-module')) {
                            return parent.getAttribute('data-section') || parent.getAttribute('data-module');
                        }
                        parent = parent.parentElement;
                    }
                    return 'main';
                };

                results.push({
                    tag: node.tagName.toLowerCase(),
                    type: (node.getAttribute('type') || '').toLowerCase(),
                    role: (node.getAttribute('role') || '').toLowerCase(),
                    text: (node.textContent || '').trim().substring(0, 100),
                    placeholder: node.getAttribute('placeholder') || '',
                    ariaLabel: node.getAttribute('aria-label') || '',
                    selector: genSelector(node),
                    interactionType: getInteractionType(node),
                    region: getRegion(node),
                    position: {
                        x: Math.round(rect.x),
                        y: Math.round(rect.y),
                        width: Math.round(rect.width),
                        height: Math.round(rect.height)
                    },
                    disabled: node.disabled || node.getAttribute('aria-disabled') === 'true',
                    visible: true
                });
            }
        }
        return results;
    }""")
    return elements


def get_page_info(page):
    """获取页面基础信息"""
    return page.evaluate("""() => {
        return {
            title: document.title,
            url: window.location.href,
            viewport: {
                width: window.innerWidth,
                height: window.innerHeight
            },
            scrollHeight: document.documentElement.scrollHeight,
            bodyClasses: document.body.className,
            landmarks: Array.from(document.querySelectorAll(
                'header, nav, main, aside, footer, [role="banner"], [role="navigation"], [role="main"], [role="complementary"]'
            )).map(el => ({
                tag: el.tagName.toLowerCase(),
                role: el.getAttribute('role') || '',
                id: el.id || '',
                ariaLabel: el.getAttribute('aria-label') || '',
                rect: (() => {
                    const r = el.getBoundingClientRect();
                    return { x: Math.round(r.x), y: Math.round(r.y), width: Math.round(r.width), height: Math.round(r.height) };
                })()
            }))
        };
    }""")


def run_discover(url, output_path, viewport):
    """探测模式：提取页面元素信息"""
    w, h = parse_viewport(viewport)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": w, "height": h})
        page = context.new_page()

        print(f"正在加载页面: {url}")
        try:
            page.goto(url, wait_until="networkidle", timeout=30000)
        except PlaywrightTimeout:
            print("警告: 页面加载超时，尝试继续...")
            page.goto(url, wait_until="domcontentloaded", timeout=15000)

        # 等待页面稳定
        page.wait_for_timeout(1000)

        page_info = get_page_info(page)
        elements = discover_elements(page)

        result = {
            "page": page_info,
            "elements": elements,
            "summary": {
                "total_elements": len(elements),
                "by_region": {},
                "by_interaction_type": {}
            }
        }

        # 统计
        for el in elements:
            region = el["region"]
            itype = el["interactionType"]
            result["summary"]["by_region"][region] = result["summary"]["by_region"].get(region, 0) + 1
            result["summary"]["by_interaction_type"][itype] = result["summary"]["by_interaction_type"].get(itype, 0) + 1

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        with open(output, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"探测完成: 发现 {len(elements)} 个可交互元素")
        print(f"结果保存到: {output}")

        browser.close()


# ── 截图模式 ────────────────────────────────────────────

def take_screenshot(page, selector, output_path, description=""):
    """对指定元素或区域截图"""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    try:
        if selector == "__full_page__":
            page.screenshot(path=str(output), full_page=True)
        elif selector == "__viewport__":
            page.screenshot(path=str(output), full_page=False)
        else:
            element = page.wait_for_selector(selector, timeout=5000)
            if element:
                element.screenshot(path=str(output))
            else:
                print(f"  警告: 未找到元素 {selector}")
                return False
    except Exception as e:
        print(f"  截图失败 ({description}): {e}")
        return False

    print(f"  截图完成: {output.name} - {description}")
    return True


def highlight_element(page, selector):
    """高亮标注元素"""
    page.evaluate(f"""(selector) => {{
        const el = document.querySelector(selector);
        if (el) {{
            el.style.outline = '3px solid #FF4444';
            el.style.outlineOffset = '2px';
            el.style.boxShadow = '0 0 10px rgba(255, 68, 68, 0.5)';
        }}
    }}""", selector)


def remove_highlight(page, selector):
    """移除高亮"""
    page.evaluate(f"""(selector) => {{
        const el = document.querySelector(selector);
        if (el) {{
            el.style.outline = '';
            el.style.outlineOffset = '';
            el.style.boxShadow = '';
        }}
    }}""", selector)


def run_capture(url, plan_path, output_dir, viewport):
    """截图模式：按计划执行截图"""
    w, h = parse_viewport(viewport)

    with open(plan_path, "r", encoding="utf-8") as f:
        plan = json.load(f)

    output = Path(output_dir)
    manifest_entries = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": w, "height": h})
        page = context.new_page()

        print(f"正在加载页面: {url}")
        try:
            page.goto(url, wait_until="networkidle", timeout=30000)
        except PlaywrightTimeout:
            print("警告: 页面加载超时，尝试继续...")
            page.goto(url, wait_until="domcontentloaded", timeout=15000)

        page.wait_for_timeout(1000)

        # ── overview 截图 ──
        if "overview" in plan:
            print("\n[overview] 全局截图...")
            overview_dir = output / "overview"

            for item in plan["overview"]:
                filename = item["filename"]
                shot_type = item.get("type", "viewport")

                if shot_type == "full_page":
                    take_screenshot(page, "__full_page__", overview_dir / filename, "全页面长截图")
                elif shot_type == "viewport":
                    take_screenshot(page, "__viewport__", overview_dir / filename, f"视口截图 {w}x{h}")
                elif shot_type == "region":
                    selector = item.get("selector", "")
                    take_screenshot(page, selector, overview_dir / filename, f"区域截图: {item.get('description', '')}")

                manifest_entries.append({
                    "category": "overview",
                    "filename": f"overview/{filename}",
                    "type": shot_type,
                    "description": item.get("description", "")
                })

        # ── elements 截图 ──
        if "elements" in plan:
            print("\n[elements] 元素截图...")
            elements_dir = output / "elements"

            for item in plan["elements"]:
                selector = item["selector"]
                base_name = item["name"]

                # 高亮标注截图
                highlight_element(page, selector)
                page.wait_for_timeout(300)
                hl_file = f"{base_name}-highlight.png"
                take_screenshot(page, selector, elements_dir / hl_file, f"高亮: {item.get('text', '')}")
                remove_highlight(page, selector)

                manifest_entry = {
                    "category": "elements",
                    "name": base_name,
                    "selector": selector,
                    "text": item.get("text", ""),
                    "interactionType": item.get("interactionType", ""),
                    "region": item.get("region", ""),
                    "screenshots": [f"elements/{hl_file}"]
                }

                # 状态截图
                if "states" in item:
                    for state in item["states"]:
                        action = state.get("action", "")
                        state_name = state.get("name", "")
                        state_file = f"{base_name}-{state_name}.png"

                        if action == "hover":
                            page.hover(selector, timeout=3000)
                        elif action == "focus":
                            page.focus(selector)
                        elif action == "click":
                            page.click(selector, timeout=3000)

                        page.wait_for_timeout(500)
                        take_screenshot(page, selector, elements_dir / state_file, f"状态: {state_name}")
                        manifest_entry["screenshots"].append(f"elements/{state_file}")

                        # 恢复状态
                        if action in ["hover", "focus"]:
                            page.mouse.move(0, 0)
                            page.evaluate("document.activeElement?.blur()")

                manifest_entries.append(manifest_entry)

        # ── interactions 截图 ──
        if "interactions" in plan:
            print("\n[interactions] 交互前后截图...")
            interactions_dir = output / "interactions"

            for item in plan["interactions"]:
                selector = item["selector"]
                base_name = item["name"]

                # 交互前
                before_file = f"{base_name}-before.png"
                take_screenshot(page, "__viewport__", interactions_dir / before_file, f"交互前: {item.get('text', '')}")

                # 执行交互
                action = item.get("action", "click")
                try:
                    if action == "click":
                        page.click(selector, timeout=5000)
                    elif action == "hover":
                        page.hover(selector, timeout=3000)
                    elif action == "toggle":
                        page.click(selector, timeout=5000)
                    elif action == "expand":
                        page.click(selector, timeout=5000)
                    elif action == "input":
                        page.fill(selector, item.get("inputValue", "示例文本"), timeout=5000)
                    elif action == "select":
                        page.select_option(selector, index=0)

                    page.wait_for_timeout(1000)
                except Exception as e:
                    print(f"  交互失败 ({base_name}): {e}")
                    continue

                # 交互后
                after_file = f"{base_name}-after.png"
                take_screenshot(page, "__viewport__", interactions_dir / after_file, f"交互后: {item.get('text', '')}")

                manifest_entries.append({
                    "category": "interactions",
                    "name": base_name,
                    "selector": selector,
                    "text": item.get("text", ""),
                    "action": action,
                    "description": item.get("description", ""),
                    "screenshots": {
                        "before": f"interactions/{before_file}",
                        "after": f"interactions/{after_file}"
                    }
                })

                # 尝试恢复页面状态（重新加载）
                if item.get("requiresReload", False):
                    page.goto(url, wait_until="networkidle", timeout=30000)
                    page.wait_for_timeout(1000)

        # ── flows 截图 ──
        if "flows" in plan:
            print("\n[flows] 流程截图...")

            for flow in plan["flows"]:
                flow_name = flow["name"]
                flow_dir = output / "flows" / flow_name
                flow_screenshots = []

                # 每个流程开始前重新加载页面
                page.goto(url, wait_until="networkidle", timeout=30000)
                page.wait_for_timeout(1000)

                for i, step in enumerate(flow["steps"], 1):
                    step_file = f"step-{i:02d}-{step['name']}.png"
                    selector = step.get("selector", "")

                    # 执行步骤动作
                    action = step.get("action", "")
                    if action and selector:
                        try:
                            if action == "click":
                                page.click(selector, timeout=5000)
                            elif action == "input":
                                page.fill(selector, step.get("inputValue", ""), timeout=5000)
                            elif action == "select":
                                page.select_option(selector, index=0)
                            elif action == "hover":
                                page.hover(selector, timeout=3000)

                            page.wait_for_timeout(800)
                        except Exception as e:
                            print(f"  流程步骤失败 ({flow_name} step {i}): {e}")

                    # 截图
                    if selector:
                        highlight_element(page, selector)
                        page.wait_for_timeout(300)

                    take_screenshot(page, "__viewport__", flow_dir / step_file,
                                    f"流程 {flow_name} 步骤 {i}: {step.get('description', '')}")

                    if selector:
                        remove_highlight(page, selector)

                    flow_screenshots.append({
                        "step": i,
                        "name": step["name"],
                        "description": step.get("description", ""),
                        "screenshot": f"flows/{flow_name}/{step_file}"
                    })

                manifest_entries.append({
                    "category": "flows",
                    "name": flow_name,
                    "description": flow.get("description", ""),
                    "steps": flow_screenshots
                })

        # ── 写入 manifest.json ──
        manifest = {
            "url": url,
            "viewport": f"{w}x{h}",
            "capturedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
            "entries": manifest_entries
        }

        manifest_path = output / "manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)

        print(f"\n截图完成! 共生成 {sum(1 for _ in output.rglob('*.png'))} 张截图")
        print(f"manifest 保存到: {manifest_path}")

        browser.close()


# ── 工具函数 ────────────────────────────────────────────

def parse_viewport(viewport_str):
    """解析视口尺寸字符串"""
    parts = viewport_str.lower().split("x")
    return int(parts[0]), int(parts[1])


# ── 入口 ────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Demo Doc Generator - 截图工具")
    subparsers = parser.add_subparsers(dest="command", help="运行模式")

    # discover 子命令
    discover_parser = subparsers.add_parser("discover", help="探测页面元素")
    discover_parser.add_argument("--url", required=True, help="目标页面 URL")
    discover_parser.add_argument("--output", default="./discovery.json", help="输出文件路径")
    discover_parser.add_argument("--viewport", default="1440x900", help="视口尺寸 (宽x高)")

    # capture 子命令
    capture_parser = subparsers.add_parser("capture", help="执行截图计划")
    capture_parser.add_argument("--url", required=True, help="目标页面 URL")
    capture_parser.add_argument("--plan", required=True, help="截图计划 JSON 文件")
    capture_parser.add_argument("--output", default="./screenshots", help="输出目录")
    capture_parser.add_argument("--viewport", default="1440x900", help="视口尺寸 (宽x高)")

    args = parser.parse_args()

    if args.command == "discover":
        run_discover(args.url, args.output, args.viewport)
    elif args.command == "capture":
        run_capture(args.url, args.plan, args.output, args.viewport)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
```

保存到 `skills/demo-doc-generator/capture/scripts/capture.py`

**Step 3: 验证脚本语法**

运行: `cd /Users/kakarrot/Developer/skillsets && python3 -c "import ast; ast.parse(open('skills/demo-doc-generator/capture/scripts/capture.py').read()); print('语法正确')"`
预期: `语法正确`

**Step 4: 提交**

```bash
git add skills/demo-doc-generator/capture/scripts/
git commit -m "feat: add capture.py playwright screenshot script"
```

---

### Task 3: 创建 setup.sh 安装脚本

**Files:**
- Create: `skills/demo-doc-generator/setup.sh`

**Step 1: 编写安装脚本**

```bash
#!/bin/bash
# Demo Doc Generator - 环境安装脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCRIPTS_DIR="$SCRIPT_DIR/capture/scripts"

echo "=== Demo Doc Generator 环境安装 ==="

# 检查 Python3
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3，请先安装 Python 3.8+"
    exit 1
fi

echo "Python: $(python3 --version)"

# 安装依赖
echo "正在安装 Playwright..."
pip3 install -r "$SCRIPTS_DIR/requirements.txt"

# 安装浏览器
echo "正在安装 Chromium 浏览器..."
python3 -m playwright install chromium

echo ""
echo "=== 安装完成! ==="
echo "使用方式: 在 Claude Code 中调用 /demo-doc-generator"
```

保存到 `skills/demo-doc-generator/setup.sh`

**Step 2: 添加执行权限**

运行: `chmod +x /Users/kakarrot/Developer/skillsets/skills/demo-doc-generator/setup.sh`

**Step 3: 提交**

```bash
git add skills/demo-doc-generator/setup.sh
git commit -m "feat: add setup.sh installation script"
```

---

### Task 4: 编写 capture 子 skill 的 SKILL.md

**Files:**
- Create: `skills/demo-doc-generator/capture/SKILL.md`

**Step 1: 编写 SKILL.md**

```markdown
---
name: demo-doc-generator:capture
description: 页面探测与分层截图：访问本地页面 → 识别可交互元素 → 智能分组 → 分层截图 → 输出 manifest.json
---

# 页面探测与截图

## 职责

访问本地前端页面 → 识别所有可交互元素 → 智能分析分组 → 制定截图计划 → 分层执行截图 → 输出结构化清单

## 脚本位置

截图脚本: `skills/demo-doc-generator/capture/scripts/capture.py`

## 执行流程

### 阶段 A: 页面探测

**输入:** 用户提供的 URL（如 `http://localhost:3000`）

**执行:**
```bash
python3 {skill_dir}/capture/scripts/capture.py discover \
  --url {url} \
  --output {project_dir}/screenshots/discovery.json \
  --viewport 1440x900
```

**输出:** `discovery.json`，包含页面上所有可交互元素的结构化信息

### 阶段 B: 智能分析（Claude 负责）

读取 `discovery.json`，执行以下分析：

#### B1: 模块发现

从 DOM 结构中识别页面的各个功能模块/区域，基于：
- HTML5 语义标签（header, nav, main, aside, footer）
- ARIA landmarks
- data-section / data-module 属性
- 视觉布局分区（位置聚类）

用 `AskUserQuestion` 卡片列出发现的模块，供用户选择要处理的模块（支持多选）。

#### B2: 元素分组与优先级

对用户选中模块内的元素进行分析：

1. **分组归类**
   - 按所属模块/区域分组
   - 同一组内按位置排序

2. **优先级判定**
   - 主要操作按钮（提交/保存/确认）→ 必截，含前后对比
   - 导航/切换类（Tab/菜单）→ 必截，展示切换效果
   - 表单输入类（输入框/下拉/开关）→ 截聚焦态 + 错误态
   - 辅助操作（重置/取消/关闭）→ 简单截一张
   - 重复性元素（列表中每行的按钮）→ 只截一个代表

3. **去重**
   - 文案相同且类型相同的元素只保留一个
   - 列表行中重复的操作按钮只保留第一个

#### B3: 业务流程识别

通过元素的上下文关系推断业务流程：
- 表单区域中的输入框 + 提交按钮 = 表单提交流程
- Tab 导航 = 切换浏览流程
- 多步骤操作序列 = 向导流程

#### B4: 输出截图计划

生成截图计划 JSON 文件（`plan.json`），结构如下：

```json
{
  "overview": [
    {"filename": "page-full.png", "type": "full_page", "description": "页面长截图"},
    {"filename": "page-1440x900.png", "type": "viewport", "description": "桌面视口截图"},
    {"filename": "module-xxx-region.png", "type": "region", "selector": "#xxx", "description": "xxx模块区域"}
  ],
  "elements": [
    {
      "name": "btn-submit",
      "selector": "#submit-btn",
      "text": "提交",
      "interactionType": "click",
      "region": "main-form",
      "states": [
        {"name": "hover", "action": "hover"},
        {"name": "disabled", "action": "none"}
      ]
    }
  ],
  "interactions": [
    {
      "name": "btn-submit",
      "selector": "#submit-btn",
      "text": "提交订单",
      "action": "click",
      "description": "点击提交按钮后显示成功提示",
      "requiresReload": true
    }
  ],
  "flows": [
    {
      "name": "flow-register",
      "description": "用户注册流程",
      "steps": [
        {"name": "click-register", "selector": "#register-btn", "action": "click", "description": "点击注册按钮"},
        {"name": "fill-form", "selector": "#email-input", "action": "input", "inputValue": "user@example.com", "description": "填写邮箱"},
        {"name": "submit", "selector": "#submit-btn", "action": "click", "description": "提交注册"}
      ]
    }
  ]
}
```

用 `AskUserQuestion` 展示截图计划摘要，用户确认后继续。

### 阶段 C: 执行截图

**执行:**
```bash
python3 {skill_dir}/capture/scripts/capture.py capture \
  --url {url} \
  --plan {project_dir}/screenshots/plan.json \
  --output {project_dir}/screenshots \
  --viewport 1440x900
```

### 阶段 D: 结果确认

截图完成后，展示 manifest.json 摘要：
- 截图总数
- 各分类数量
- 发现的业务流程

用 `AskUserQuestion` 确认截图结果，用户确认后返回主入口继续文档生成。

## 输出产物

```
{project_dir}/screenshots/
├── overview/              全局截图
├── elements/              元素标注截图
├── interactions/          交互前后截图
├── flows/                 流程串联截图
│   └── flow-xxx/
│       ├── step-01-xxx.png
│       └── step-02-xxx.png
├── discovery.json         探测结果（中间产物）
├── plan.json              截图计划（中间产物）
└── manifest.json          结构化截图清单（最终产物）
```

## 注意事项

- 脚本以 headless 模式运行，不弹出浏览器窗口
- 页面加载超时默认 30 秒，超时后降级使用 domcontentloaded
- 交互截图后如需恢复页面状态，会重新加载页面
- 所有截图为 PNG 格式
```

保存到 `skills/demo-doc-generator/capture/SKILL.md`

**Step 2: 提交**

```bash
git add skills/demo-doc-generator/capture/SKILL.md
git commit -m "feat: add capture sub-skill SKILL.md"
```

---

### Task 5: 编写 product-spec 子 skill 的 SKILL.md

**Files:**
- Create: `skills/demo-doc-generator/product-spec/SKILL.md`

**Step 1: 编写 SKILL.md**

```markdown
---
name: demo-doc-generator:product-spec
description: 产品文档生成：基于截图和 manifest.json 生成面向团队的产品规格文档，含业务流程图和数据流转图
---

# 产品文档生成

## 职责

读取 manifest.json + 截图 → 生成面向产品/开发/设计/测试团队的产品规格文档

## 读者画像

- 产品经理 → 确认功能是否符合预期
- 设计师 → 核对交互细节
- 前端开发 → 明确交互规格
- 测试 → 提取测试用例

## 硬性规则

<HARD-RULES>
1. **全文自然语言**：禁止出现任何技术代码（CSS 选择器、API 接口、HTML 标签、JavaScript 代码等）
2. **业务语言沟通**：用产品/业务语言描述功能，不用技术语言
3. **Mermaid 图**：用于流程可视化，不算"代码"，必须包含
4. **截图引用**：使用相对路径 `../screenshots/...`
5. **中文输出**：全文使用简体中文
</HARD-RULES>

## 输入

- `{project_dir}/screenshots/manifest.json` — 截图清单
- `{project_dir}/screenshots/` — 截图目录

## 输出

- `{project_dir}/docs/product-spec.md`

## 文档结构

按以下结构生成文档，每个章节根据 manifest.json 中的实际数据填充。

### 一、模块概述

- 模块定位与价值（一句话描述这个模块解决什么问题）
- 插入全局截图（标注版，来自 `overview/`）
- 功能清单表格：

| 序号 | 功能名称 | 所属区域 | 功能简述 |
|------|----------|----------|----------|

### 二、页面结构

- 布局分区图（插入 overview 截图 + 区域标注说明）
- 各区域说明表格：

| 区域名称 | 功能定位 | 包含的主要功能 |
|----------|----------|----------------|

- 响应式说明（如有不同视口截图则对比说明）

### 三、功能说明（核心章节）

按模块/区域分组，每个功能元素用以下卡片格式描述：

---

#### 功能名称：{元素文案}

**功能定位：** 一句话说明用途

**所属区域：** {区域名}

**触发条件：** 用户在什么场景下使用此功能

**禁用条件：** 什么情况下此功能不可用（如有）

**操作方式：** 用户如何操作（点击/输入/选择等）

| 操作前 | 操作后 |
|--------|--------|
| ![操作前](../screenshots/interactions/xxx-before.png) | ![操作后](../screenshots/interactions/xxx-after.png) |

**交互效果：**
- 操作后的视觉变化
- 反馈方式（提示信息、页面跳转、内容刷新等）

**边界情况：**
- 异常场景及系统响应
- 网络异常时的表现

---

### 四、业务流程

对 manifest.json 中 `flows` 分类下的每个流程：

#### 流程名称：{flow.description}

**流程图：**

```mermaid
flowchart TD
    A[步骤1描述] --> B[步骤2描述]
    B --> C[步骤3描述]
    C --> D{是否成功?}
    D -->|是| E[成功结果]
    D -->|否| F[失败处理]
```

**分步说明：**

| 步骤 | 操作 | 截图 | 说明 |
|------|------|------|------|
| 1 | {step.description} | ![](../screenshots/flows/xxx/step-01-xxx.png) | 详细说明 |
| 2 | ... | ... | ... |

**异常路径：**
- 描述可能的异常情况及系统如何处理

### 五、数据流转

根据对页面功能的理解，绘制数据流转图：

```mermaid
sequenceDiagram
    participant U as 用户
    participant P as 页面
    participant S as 系统

    U->>P: 操作描述
    P->>S: 请求描述
    S-->>P: 响应描述
    P-->>U: 反馈描述
```

说明各模块间的数据传递关系和依赖。

### 六、状态流转

列出页面/模块的各种状态及切换条件：

```mermaid
stateDiagram-v2
    [*] --> 初始状态
    初始状态 --> 编辑中 : 用户开始操作
    编辑中 --> 提交中 : 点击提交
    提交中 --> 成功 : 请求成功
    提交中 --> 失败 : 请求失败
    失败 --> 编辑中 : 重试
```

| 状态 | 描述 | 对应截图 |
|------|------|----------|

## 生成步骤

1. 读取 `manifest.json`，理解所有截图和元素的关系
2. 逐一阅读 overview 截图，理解页面全局结构
3. 逐一阅读 elements 和 interactions 截图，理解每个功能
4. 阅读 flows 截图，理解业务流程
5. 按上述文档结构组织内容
6. 生成 Mermaid 流程图、序列图、状态图
7. 输出到 `docs/product-spec.md`
8. 展示文档摘要（章节列表 + 字数统计）
```

保存到 `skills/demo-doc-generator/product-spec/SKILL.md`

**Step 2: 提交**

```bash
git add skills/demo-doc-generator/product-spec/SKILL.md
git commit -m "feat: add product-spec sub-skill SKILL.md"
```

---

### Task 6: 编写 user-guide 子 skill 的 SKILL.md

**Files:**
- Create: `skills/demo-doc-generator/user-guide/SKILL.md`

**Step 1: 编写 SKILL.md**

```markdown
---
name: demo-doc-generator:user-guide
description: 用户操作说明生成：基于截图和 manifest.json 生成面向终端用户的 Step by Step 操作手册
---

# 用户操作说明生成

## 职责

读取 manifest.json + 截图 → 生成面向终端用户的 Step by Step 操作手册

## 读者画像

- 终端用户 → 不懂技术，需要被引导完成操作
- 客服人员 → 按图指导用户解决问题
- 培训讲师 → 教学材料

## 硬性规则

<HARD-RULES>
1. **零代码、零技术术语**：禁止出现任何代码、CSS、HTML、API、选择器等技术内容
2. **零技术术语**：不使用"表单"、"组件"、"接口"等术语，用"填写信息"、"功能区域"等日常用语替代
3. **禁止暴露核心竞争力**：不描述技术实现细节、算法逻辑、架构信息
4. **口语化表达**：用"你"称呼读者，用轻松友好的语气
5. **按任务组织**：以"如何做某事"为单位，不按功能/模块组织
6. **每步配截图**：操作指南中每个步骤必须配截图
7. **中文输出**：全文使用简体中文
</HARD-RULES>

## 输入

- `{project_dir}/screenshots/manifest.json` — 截图清单
- `{project_dir}/screenshots/` — 截图目录

## 输出

- `{project_dir}/docs/user-guide.md`

## 文档结构

### 一、快速开始

用一段轻松的文字告诉用户这个功能能帮他做什么（不超过 3 句话），用场景化描述。

插入全局页面截图（干净版，不带标注，来自 `overview/`）。

提供 30 秒上手指引：用 3-5 个要点概括最核心的操作路径。

### 二、功能导航

用截图 + 简明文字告诉用户页面各区域分别是做什么的。

格式示例：

> **导航栏**（页面顶部）
>
> 在这里你可以切换不同的功能模块。
>
> ![导航栏](../screenshots/overview/module-nav-region.png)

每个区域 2-3 句话，不要过度展开。

### 三、操作指南（核心章节）

根据 manifest.json 中的 `flows` 和 `interactions`，组织成一个个独立的任务。

每个任务的格式：

---

#### 如何{任务描述}

**Step 1:** {操作描述，口语化}

![Step 1](../screenshots/flows/xxx/step-01-xxx.png)

**Step 2:** {操作描述}

![Step 2](../screenshots/flows/xxx/step-02-xxx.png)

...

完成！{确认性描述，告诉用户操作成功的标志}

---

**任务组织原则：**
- 从 flows 中提取多步骤操作 → 每个 flow 对应一个"如何xxx"任务
- 从 interactions 中提取单步操作 → 相关的合并为一个任务
- 按使用频率排序（基础操作在前，高级操作在后）
- 任务名称用"如何"开头（如何修改密码、如何导出数据）

### 四、常见问题 FAQ

基于对页面功能的理解，预测用户可能遇到的问题。

格式：

**Q: 问题描述？**

A: 解答。{如果相关，配截图}

![](../screenshots/elements/xxx.png)

**常见问题方向：**
- 按钮点不了 / 变灰了怎么办？→ 检查前置条件
- 操作后没反应？→ 等待/刷新
- 保存失败？→ 检查必填项
- 找不到某个功能？→ 指引位置

至少生成 3-5 个 FAQ。

### 五、注意事项

用简洁的条目列出使用建议和注意事项。

格式：

**小贴士：**
- {实用建议}

**注意：**
- {需要留意的事项}

**请勿：**
- {应该避免的操作}

## 生成步骤

1. 读取 `manifest.json`，理解所有截图和元素的关系
2. 阅读 overview 截图，理解页面全局布局
3. 阅读 flows 截图，理解操作流程 → 转化为"如何xxx"任务
4. 阅读 interactions 截图，补充单步操作任务
5. 按上述文档结构组织内容
6. 确保每个操作步骤都配了截图
7. 生成 FAQ（基于对功能的理解预测常见问题）
8. 输出到 `docs/user-guide.md`
9. 展示文档摘要（任务列表 + FAQ 数量 + 字数统计）
```

保存到 `skills/demo-doc-generator/user-guide/SKILL.md`

**Step 2: 提交**

```bash
git add skills/demo-doc-generator/user-guide/SKILL.md
git commit -m "feat: add user-guide sub-skill SKILL.md"
```

---

### Task 7: 编写主入口 SKILL.md

**Files:**
- Create: `skills/demo-doc-generator/SKILL.md`

**Step 1: 编写主入口 SKILL.md**

```markdown
---
name: demo-doc-generator
description: 前端Demo文档生成器（主入口），页面探测 → 分层截图 → 产品文档 + 用户操作说明，可对任何 localhost 前端页面使用
---

# 前端 Demo 文档生成器

## 概述

通用型工具：对任何本地前端页面（localhost）进行自动探测、分层截图，并生成两类文档：
- **产品文档**（product-spec.md）：面向产品/开发/设计/测试团队
- **用户操作说明**（user-guide.md）：面向终端用户

核心原则：**截图只做一次，文档各取所需**。

## 子 Skill 团队

| 子 Skill | 职责 | SKILL.md 位置 |
|----------|------|---------------|
| capture | 页面探测 + 分层截图 | `capture/SKILL.md` |
| product-spec | 产品文档生成 | `product-spec/SKILL.md` |
| user-guide | 用户操作说明生成 | `user-guide/SKILL.md` |

**重要:** 子 skill 不通过 Skill tool 嵌套调用，而是直接读取对应 `子skill/SKILL.md` 文件并在当前上下文中就地执行。

## 启动流程

### Step 1: 确定 URL

如果用户在调用时传入了 URL（如 `/demo-doc-generator http://localhost:3000`），直接使用。

否则，询问用户：

```
请提供要生成文档的页面 URL（如 http://localhost:3000）
```

### Step 2: 检查已有截图

检查当前项目目录下是否已有 `screenshots/manifest.json`：

- **有 manifest.json** → 用 `AskUserQuestion` 询问：
  - 基于已有截图生成文档（跳过截图阶段）
  - 重新截图并生成文档（覆盖已有截图）

- **无 manifest.json** → 直接进入截图阶段

### Step 3: 确定输出内容

用 `AskUserQuestion` 询问要生成哪些文档：
- 全部生成（产品文档 + 用户操作说明）
- 只生成产品文档
- 只生成用户操作说明

## 执行流程

```
阶段 0        阶段 1         阶段 2          阶段 3
页面探测  →   截图执行  →    产品文档  →     用户指南

· 加载页面     · 生成截图计划   · 读取 manifest  · 读取 manifest
· 提取 DOM     · ⏸ 用户确认    · 阅读截图       · 阅读截图
· 发现模块     · 执行截图      · 生成文档       · 生成文档
· ⏸ 用户选模块  · 输出 manifest · 输出 md        · 输出 md
```

### 阶段 0: 页面探测与模块发现

读取 `capture/SKILL.md`，执行**阶段 A**（页面探测）。

探测完成后，从 `discovery.json` 中提取模块列表，用 `AskUserQuestion` 展示卡片让用户选择要处理的模块（支持多选）。

卡片格式示例：
```
发现以下模块，请选择要处理的模块：
□ 导航栏 — 3 个按钮
□ 用户管理 — 8 个输入项 + 2 个按钮
□ 数据看板 — 5 个图表区域
□ 系统设置 — 4 个开关 + 1 个表单
```

### ⏸ 确认节点 1: 模块选择

用户选择后继续。

### 阶段 1: 智能分析与截图

继续执行 `capture/SKILL.md` 的**阶段 B**（智能分析）和**阶段 C**（执行截图）。

- Claude 对选中模块的元素进行分组、优先级判定、流程识别
- 生成截图计划 JSON

### ⏸ 确认节点 2: 截图计划

展示截图计划摘要：
```
截图计划:
· 全局截图: N 张
· 元素截图: N 张（M 个元素）
· 交互截图: N 张（M 个交互）
· 流程截图: N 张（M 个流程）
· 预计截图总数: N 张
```

用户确认后执行截图。

截图完成后展示结果摘要。

### ⏸ 确认节点 3: 截图结果

展示截图结果：
```
截图完成:
· 实际截图: N 张
· 输出目录: screenshots/
· manifest.json 已生成
```

### 阶段 2: 产品文档生成

如果用户选择了生成产品文档：

1. 读取 `product-spec/SKILL.md`
2. 读取 `screenshots/manifest.json`
3. 逐一阅读相关截图（使用 Read 工具读取图片）
4. 按 SKILL.md 中定义的文档结构生成 `docs/product-spec.md`
5. 展示文档摘要

### 阶段 3: 用户操作说明生成

如果用户选择了生成用户操作说明：

1. 读取 `user-guide/SKILL.md`
2. 读取 `screenshots/manifest.json`（复用已读取的数据）
3. 逐一阅读相关截图
4. 按 SKILL.md 中定义的文档结构生成 `docs/user-guide.md`
5. 展示文档摘要

### 完成

展示最终摘要：
```
文档生成完成!
· 截图: screenshots/ ({N} 张)
· 产品文档: docs/product-spec.md ({X} 字)
· 用户指南: docs/user-guide.md ({Y} 字)
```

## 增量更新

当检测到已有 `manifest.json` 且用户选择重新截图时：

1. 重新执行页面探测
2. 与旧 manifest 对比，找出新增/删除/变化的元素
3. 只对变化部分重新截图
4. 合并 manifest
5. 重新生成文档

## 注意事项

- 首次使用前需运行 `setup.sh` 安装 Playwright 和 Chromium
- 确保目标页面的本地开发服务已启动
- 截图基于 headless 浏览器，不会弹出窗口
- 截图输出到当前项目的 `screenshots/` 目录
- 文档输出到当前项目的 `docs/` 目录
```

保存到 `skills/demo-doc-generator/SKILL.md`

**Step 2: 提交**

```bash
git add skills/demo-doc-generator/SKILL.md
git commit -m "feat: add main entry SKILL.md with orchestration logic"
```

---

### Task 8: 创建符号链接并验证

**Files:**
- Create: symlink `~/.claude/skills/demo-doc-generator`

**Step 1: 创建符号链接**

```bash
ln -s /Users/kakarrot/Developer/skillsets/skills/demo-doc-generator /Users/kakarrot/.claude/skills/demo-doc-generator
```

**Step 2: 验证符号链接**

运行: `ls -la /Users/kakarrot/.claude/skills/demo-doc-generator`
预期: 指向 `/Users/kakarrot/Developer/skillsets/skills/demo-doc-generator`

**Step 3: 验证所有文件就位**

运行: `find /Users/kakarrot/Developer/skillsets/skills/demo-doc-generator -type f | sort`
预期输出:
```
skills/demo-doc-generator/SKILL.md
skills/demo-doc-generator/capture/SKILL.md
skills/demo-doc-generator/capture/scripts/capture.py
skills/demo-doc-generator/capture/scripts/requirements.txt
skills/demo-doc-generator/capture/skill.json
skills/demo-doc-generator/product-spec/SKILL.md
skills/demo-doc-generator/product-spec/skill.json
skills/demo-doc-generator/setup.sh
skills/demo-doc-generator/skill.json
skills/demo-doc-generator/user-guide/SKILL.md
skills/demo-doc-generator/user-guide/skill.json
```

**Step 4: 提交最终状态**

```bash
git add -A
git commit -m "feat: complete demo-doc-generator skill implementation"
```

---

### Task 9: 更新项目 CLAUDE.md

**Files:**
- Modify: `/Users/kakarrot/Developer/skillsets/CLAUDE.md`

**Step 1: 在 CLAUDE.md 的 Skills 列表中添加 demo-doc-generator**

在"当前 Skills"章节中添加：

```markdown
**9. demo-doc-generator** (`/demo-doc-generator`)
- 前端 Demo 文档生成器
- 对任何 localhost 前端页面进行自动探测、分层截图、文档生成
- 包含 3 个子 skill：
  - `demo-doc-generator:capture` - 页面探测 + 分层截图
  - `demo-doc-generator:product-spec` - 产品文档生成（业务流程图 + 数据流转图）
  - `demo-doc-generator:user-guide` - 用户操作说明生成（Step by Step）
```

在"Skills 使用指南"表格中添加：

```markdown
| `demo-doc-generator` | 从前端Demo生成产品文档和用户手册 | localhost URL | 截图 + 产品文档 + 用户指南 |
```

在"目录结构"中添加：

```markdown
│   ├── demo-doc-generator/            # 前端Demo文档生成器
│   │   ├── skill.json
│   │   ├── SKILL.md
│   │   ├── setup.sh
│   │   ├── capture/
│   │   │   ├── skill.json
│   │   │   ├── SKILL.md
│   │   │   └── scripts/
│   │   │       ├── capture.py
│   │   │       └── requirements.txt
│   │   ├── product-spec/
│   │   │   ├── skill.json
│   │   │   └── SKILL.md
│   │   └── user-guide/
│   │       ├── skill.json
│   │       └── SKILL.md
```

**Step 2: 提交**

```bash
git add CLAUDE.md
git commit -m "docs: add demo-doc-generator to project CLAUDE.md"
```

---

### Task 10: 运行 setup 并端到端测试

**Step 1: 运行安装脚本**

```bash
cd /Users/kakarrot/Developer/skillsets
bash skills/demo-doc-generator/setup.sh
```

预期: Playwright 和 Chromium 安装成功

**Step 2: 测试 discover 模式**

找一个正在运行的本地服务进行测试，或启动一个简单的测试页面：

```bash
# 如果没有现成的本地服务，用 Python 启动一个简单的
mkdir -p /tmp/demo-test && echo '<html><body><h1>Test</h1><button id="btn1">Submit</button><input type="text" placeholder="Email"><a href="#">Link</a></body></html>' > /tmp/demo-test/index.html
cd /tmp/demo-test && python3 -m http.server 18080 &

# 运行 discover
python3 /Users/kakarrot/Developer/skillsets/skills/demo-doc-generator/capture/scripts/capture.py discover \
  --url http://localhost:18080 \
  --output /tmp/demo-test/discovery.json

# 查看结果
cat /tmp/demo-test/discovery.json | python3 -m json.tool | head -50
```

预期: 发现 button、input、a 等元素

**Step 3: 测试 capture 模式**

创建一个最简截图计划并执行：

```bash
cat > /tmp/demo-test/plan.json << 'EOF'
{
  "overview": [
    {"filename": "page-full.png", "type": "full_page", "description": "全页面截图"},
    {"filename": "page-viewport.png", "type": "viewport", "description": "视口截图"}
  ],
  "elements": [
    {
      "name": "btn-submit",
      "selector": "#btn1",
      "text": "Submit",
      "interactionType": "click",
      "region": "main"
    }
  ],
  "interactions": [],
  "flows": []
}
EOF

python3 /Users/kakarrot/Developer/skillsets/skills/demo-doc-generator/capture/scripts/capture.py capture \
  --url http://localhost:18080 \
  --plan /tmp/demo-test/plan.json \
  --output /tmp/demo-test/screenshots

# 验证输出
ls -la /tmp/demo-test/screenshots/overview/
ls -la /tmp/demo-test/screenshots/elements/
cat /tmp/demo-test/screenshots/manifest.json | python3 -m json.tool
```

预期: 截图文件和 manifest.json 正确生成

**Step 4: 清理测试环境**

```bash
# 停止测试服务器
kill %1 2>/dev/null
rm -rf /tmp/demo-test
```

**Step 5: 确认完成后提交（如有修复）**

如果测试中发现问题并修复了代码：
```bash
git add -A
git commit -m "fix: fix issues found during e2e testing"
```
