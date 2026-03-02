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
                    // 优先使用稳定属性
                    if (el.id) return `#${CSS.escape(el.id)}`;
                    if (el.getAttribute('data-testid')) return `[data-testid="${el.getAttribute('data-testid')}"]`;
                    if (el.getAttribute('data-cy')) return `[data-cy="${el.getAttribute('data-cy')}"]`;
                    if (el.getAttribute('name')) return `${el.tagName.toLowerCase()}[name="${el.getAttribute('name')}"]`;

                    // 构建从根到元素的完整路径，确保唯一性
                    const buildPath = (node) => {
                        const segments = [];
                        let current = node;
                        while (current && current !== document.body && current !== document.documentElement) {
                            let seg = current.tagName.toLowerCase();

                            // 尝试用 class 缩短路径
                            if (current.className && typeof current.className === 'string') {
                                const cls = current.className.trim().split(/\\s+/).filter(c => !c.match(/^(active|hover|focus|selected|open|show|hidden|disabled)/)).slice(0, 2).map(c => CSS.escape(c)).join('.');
                                if (cls) {
                                    const candidate = seg + '.' + cls;
                                    if (document.querySelectorAll(candidate).length === 1) {
                                        segments.unshift(candidate);
                                        return segments.join(' > ');
                                    }
                                    seg = candidate;
                                }
                            }

                            // 加 nth-of-type 保证同级唯一
                            const parent = current.parentElement;
                            if (parent) {
                                const siblings = Array.from(parent.children).filter(c => c.tagName === current.tagName);
                                if (siblings.length > 1) {
                                    const idx = siblings.indexOf(current) + 1;
                                    seg += `:nth-of-type(${idx})`;
                                }
                            }

                            segments.unshift(seg);

                            // 检查当前路径是否已唯一
                            const fullPath = segments.join(' > ');
                            if (document.querySelectorAll(fullPath).length === 1) {
                                return fullPath;
                            }

                            current = parent;
                        }
                        return segments.join(' > ');
                    };

                    return buildPath(el);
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

                // 获取关联 label 文本
                const getLabel = (el) => {
                    // 1. <label for="id"> 关联
                    if (el.id) {
                        const label = document.querySelector(`label[for="${CSS.escape(el.id)}"]`);
                        if (label) return label.textContent.trim().substring(0, 50);
                    }
                    // 2. 父级 <label> 包裹
                    const parentLabel = el.closest('label');
                    if (parentLabel) {
                        const text = parentLabel.textContent.trim().substring(0, 50);
                        const inputText = (el.value || el.textContent || '').trim();
                        return text.replace(inputText, '').trim() || text;
                    }
                    // 3. aria-label
                    if (el.getAttribute('aria-label')) return el.getAttribute('aria-label');
                    // 4. placeholder 兜底
                    return el.getAttribute('placeholder') || '';
                };

                // 字段分类
                const getFieldCategory = (el) => {
                    const type = (el.getAttribute('type') || '').toLowerCase();
                    const name = (el.getAttribute('name') || '').toLowerCase();
                    const autocomplete = (el.getAttribute('autocomplete') || '').toLowerCase();
                    const placeholder = (el.getAttribute('placeholder') || '').toLowerCase();
                    const label = getLabel(el).toLowerCase();
                    const all = `${type} ${name} ${autocomplete} ${placeholder} ${label}`;

                    if (type === 'password' || autocomplete.includes('password')) return 'password';
                    if (type === 'email' || autocomplete.includes('email') || name.includes('email')) return 'email';
                    if (type === 'tel' || /phone|tel|手机|电话|mobile/.test(all)) return 'phone';
                    if (/username|用户名|账号|account/.test(all) && type !== 'password') return 'username';
                    if (type === 'url') return 'url';
                    if (type === 'number' || (el.getAttribute('inputmode') || '').toLowerCase() === 'numeric') return 'number';
                    if (['date', 'datetime-local', 'time', 'month', 'week'].includes(type)) return 'date';
                    if (/code|验证码|captcha|otp/.test(all)) return 'code';
                    if (/身份证|idcard|id.?number|identity/.test(all)) return 'id_number';
                    if (autocomplete.includes('address') || /地址|address/.test(all)) return 'address';
                    if (/name|姓名|昵称|名称|real.?name/.test(all) && !/username|用户名|账号/.test(all)) return 'name';
                    return 'generic';
                };

                // 获取输入框校验元数据
                const getInputMeta = (el) => {
                    const tag = el.tagName.toLowerCase();
                    if (tag !== 'input' && tag !== 'textarea' && tag !== 'select') return null;

                    return {
                        inputType: (el.getAttribute('type') || (tag === 'textarea' ? 'textarea' : tag === 'select' ? 'select' : 'text')).toLowerCase(),
                        name: el.getAttribute('name') || '',
                        autocomplete: el.getAttribute('autocomplete') || '',
                        label: getLabel(el),
                        required: el.required || el.getAttribute('aria-required') === 'true',
                        maxlength: el.maxLength > 0 && el.maxLength < 524288 ? el.maxLength : null,
                        minlength: el.minLength > 0 ? el.minLength : null,
                        pattern: el.getAttribute('pattern') || null,
                        min: el.getAttribute('min') || null,
                        max: el.getAttribute('max') || null,
                        step: el.getAttribute('step') || null,
                        title: el.getAttribute('title') || '',
                        inputMode: el.getAttribute('inputmode') || '',
                        fieldCategory: getFieldCategory(el)
                    };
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
                    visible: true,
                    inputMeta: getInputMeta(node)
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


def run_login(url, storage_state_path, timeout=120):
    """登录模式：打开有头浏览器让用户手动登录，保存登录态"""
    output = Path(storage_state_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    from urllib.parse import urlparse
    login_path = urlparse(url).path or "/"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        print(f"正在打开页面: {url}")
        page.goto(url, wait_until="networkidle", timeout=30000)

        print("请在浏览器中完成登录操作...")
        print(f"检测到离开 {login_path} 页面后自动保存登录态（超时 {timeout}s）")

        # 等待 URL 从登录页变化
        elapsed = 0
        while elapsed < timeout:
            current_path = urlparse(page.url).path
            if current_path != login_path:
                print(f"检测到页面跳转到: {page.url}")
                page.wait_for_timeout(2000)  # 等待页面稳定
                break
            page.wait_for_timeout(1000)
            elapsed += 1

        if elapsed >= timeout:
            print("超时，但仍尝试保存当前状态...")

        context.storage_state(path=str(output))
        print(f"登录态已保存到: {output}")

        browser.close()


def run_discover(url, output_path, viewport, storage_state=None):
    """探测模式：提取页面元素信息"""
    w, h = parse_viewport(viewport)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx_opts = {"viewport": {"width": w, "height": h}}
        if storage_state and Path(storage_state).exists():
            ctx_opts["storage_state"] = storage_state
        context = browser.new_context(**ctx_opts)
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


def run_capture(url, plan_path, output_dir, viewport, storage_state=None, page_name=None):
    """截图模式：按计划执行截图"""
    w, h = parse_viewport(viewport)

    with open(plan_path, "r", encoding="utf-8") as f:
        plan = json.load(f)

    output = Path(output_dir)
    manifest_entries = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx_opts = {"viewport": {"width": w, "height": h}}
        if storage_state and Path(storage_state).exists():
            ctx_opts["storage_state"] = storage_state
        context = browser.new_context(**ctx_opts)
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
                    "screenshots": [{"name": "highlight", "path": f"elements/{hl_file}"}]
                }

                # 透传 inputMeta（如有）
                if item.get("inputMeta"):
                    manifest_entry["inputMeta"] = item["inputMeta"]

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
                        manifest_entry["screenshots"].append({"name": state_name, "path": f"elements/{state_file}"})

                        # 恢复状态
                        if action in ["hover", "focus"]:
                            page.mouse.move(0, 0)
                            page.evaluate("document.activeElement?.blur()")
                        elif action == "click":
                            # click 可能触发弹窗/导航/状态变化，重新加载页面恢复
                            page.goto(url, wait_until="networkidle", timeout=30000)
                            page.wait_for_timeout(1000)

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
                    "screenshots": [
                        {"name": "before", "path": f"interactions/{before_file}"},
                        {"name": "after", "path": f"interactions/{after_file}"}
                    ]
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
        # 多页面模式下为每个 entry 标注来源页面
        if page_name:
            for entry in manifest_entries:
                entry["page"] = page_name

        manifest = {
            "url": url,
            "pageName": page_name,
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

    # login 子命令
    login_parser = subparsers.add_parser("login", help="打开浏览器手动登录并保存登录态")
    login_parser.add_argument("--url", required=True, help="登录页面 URL")
    login_parser.add_argument("--storage-state", default="./screenshots/auth.json", help="登录态保存路径")

    # discover 子命令
    discover_parser = subparsers.add_parser("discover", help="探测页面元素")
    discover_parser.add_argument("--url", required=True, help="目标页面 URL")
    discover_parser.add_argument("--output", default="./discovery.json", help="输出文件路径")
    discover_parser.add_argument("--viewport", default="1440x900", help="视口尺寸 (宽x高)")
    discover_parser.add_argument("--storage-state", default=None, help="登录态文件路径")

    # capture 子命令
    capture_parser = subparsers.add_parser("capture", help="执行截图计划")
    capture_parser.add_argument("--url", required=True, help="目标页面 URL")
    capture_parser.add_argument("--plan", required=True, help="截图计划 JSON 文件")
    capture_parser.add_argument("--output", default="./screenshots", help="输出目录")
    capture_parser.add_argument("--viewport", default="1440x900", help="视口尺寸 (宽x高)")
    capture_parser.add_argument("--storage-state", default=None, help="登录态文件路径")
    capture_parser.add_argument("--page-name", default=None, help="页面名称，多页面模式下用于标注 manifest entry 来源")

    args = parser.parse_args()

    if args.command == "login":
        run_login(args.url, args.storage_state)
    elif args.command == "discover":
        run_discover(args.url, args.output, args.viewport, args.storage_state)
    elif args.command == "capture":
        run_capture(args.url, args.plan, args.output, args.viewport, args.storage_state, args.page_name)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
