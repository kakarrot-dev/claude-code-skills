#!/usr/bin/env python3
"""
自动评分脚本 - 评估测试输出是否满足 assertions
"""

import json
import os
import sys
from pathlib import Path

def grade_rag_chatbot(output_dir):
    """评估 RAG chatbot 测试"""
    results = []
    outputs = Path(output_dir) / "outputs"

    # 检查文件存在性
    has_analysis = (outputs / "project-analysis.md").exists()
    has_papers = (outputs / "papers-list.md").exists()
    has_guide = (outputs / "implementation-guide.md").exists()

    results.append({
        "text": "生成了项目分析文件",
        "passed": has_analysis,
        "evidence": f"project-analysis.md {'存在' if has_analysis else '不存在'}"
    })

    results.append({
        "text": "生成了论文列表文件",
        "passed": has_papers,
        "evidence": f"papers-list.md {'存在' if has_papers else '不存在'}"
    })

    results.append({
        "text": "生成了落地指导方案",
        "passed": has_guide,
        "evidence": f"implementation-guide.md {'存在' if has_guide else '不存在'}"
    })

    # 检查内容
    if has_analysis:
        content = (outputs / "project-analysis.md").read_text()
        has_tech = all(k in content for k in ["Python", "FastAPI", "LangChain", "Pinecone"])
        has_problems = "召回" in content and "幻觉" in content

        results.append({
            "text": "识别了正确的技术栈",
            "passed": has_tech,
            "evidence": f"提到了 {'所有' if has_tech else '部分'} 关键技术"
        })

        results.append({
            "text": "识别了核心问题",
            "passed": has_problems,
            "evidence": f"{'提到' if has_problems else '未提到'} 召回率和幻觉问题"
        })

    if has_papers:
        content = (outputs / "papers-list.md").read_text()
        paper_count = content.count("##") - 1  # 减去标题
        rag_related = sum(1 for k in ["RAG", "检索", "幻觉", "retrieval", "hallucination"] if k in content)

        results.append({
            "text": "找到了足够数量的论文",
            "passed": paper_count >= 8,
            "evidence": f"找到 {paper_count} 篇论文"
        })

        results.append({
            "text": "论文与问题相关",
            "passed": rag_related >= 3,
            "evidence": f"发现 {rag_related} 个相关关键词"
        })

    if has_guide:
        content = (outputs / "implementation-guide.md").read_text()
        has_steps = content.count("步骤") >= 3 or content.count("Step") >= 3
        has_priority = "优先级" in content or "priority" in content.lower()
        has_learning = "论文" in content and ("代码" in content or "GitHub" in content)

        results.append({
            "text": "提供了具体实施步骤",
            "passed": has_steps,
            "evidence": f"{'包含' if has_steps else '缺少'} 实施步骤"
        })

        results.append({
            "text": "包含优先级评估",
            "passed": has_priority,
            "evidence": f"{'包含' if has_priority else '缺少'} 优先级评估"
        })

        results.append({
            "text": "提供了学习路径",
            "passed": has_learning,
            "evidence": f"{'包含' if has_learning else '缺少'} 学习资源"
        })

    return results

def grade_nextjs_ai(output_dir):
    """评估 Next.js AI 测试"""
    results = []
    outputs = Path(output_dir) / "outputs"

    files = list(outputs.glob("*.md"))
    has_files = len(files) >= 3

    results.append({
        "text": "生成了完整的三个文件",
        "passed": has_files,
        "evidence": f"生成了 {len(files)} 个文件"
    })

    # 检查内容
    all_content = ""
    for f in files:
        all_content += f.read_text()

    has_nextjs = any(k in all_content for k in ["Next.js", "React", "TypeScript"])
    has_ai_papers = sum(1 for k in ["AI", "代码生成", "UI", "性能", "code generation"] if k in all_content) >= 3
    paper_count = all_content.count("##") - len(files)
    has_priority = "优先级" in all_content or "priority" in all_content.lower()

    results.append({
        "text": "识别了 Next.js 技术栈",
        "passed": has_nextjs,
        "evidence": f"{'提到' if has_nextjs else '未提到'} Next.js/React"
    })

    results.append({
        "text": "找到了前端相关的 AI 论文",
        "passed": has_ai_papers,
        "evidence": f"发现前端 AI 相关内容"
    })

    results.append({
        "text": "论文数量达标",
        "passed": paper_count >= 8,
        "evidence": f"约 {paper_count} 篇论文"
    })

    results.append({
        "text": "提供了前端场景的落地方案",
        "passed": "实施" in all_content or "implementation" in all_content.lower(),
        "evidence": "包含实施方案"
    })

    results.append({
        "text": "包含优先级评估",
        "passed": has_priority,
        "evidence": f"{'包含' if has_priority else '缺少'} 优先级"
    })

    return results

def grade_recommendation_system(output_dir):
    """评估推荐系统测试"""
    results = []
    outputs = Path(output_dir) / "outputs"
    files = list(outputs.glob("*.md"))
    
    has_three = len([f for f in files if f.name in ["project-analysis.md", "papers-list.md", "implementation-guide.md"]]) == 3
    results.append({"text": "生成了完整的三个文件", "passed": has_three, "evidence": f"标准文件: {has_three}"})
    
    all_content = "".join(f.read_text() for f in files)
    has_tech = all(k in all_content for k in ["PyTorch", "Redis", "Kafka"])
    has_problems = "冷启动" in all_content and "延迟" in all_content
    
    results.append({"text": "识别了推荐系统技术栈", "passed": has_tech, "evidence": f"{'提到' if has_tech else '未提到'} 技术栈"})
    results.append({"text": "识别了冷启动和延迟问题", "passed": has_problems, "evidence": f"{'提到' if has_problems else '未提到'} 问题"})
    results.append({"text": "找到了推荐系统相关论文", "passed": "推荐" in all_content, "evidence": "包含推荐系统内容"})
    results.append({"text": "论文数量达标", "passed": all_content.count("##") >= 8, "evidence": f"约 {all_content.count('##')} 个标题"})
    results.append({"text": "方案针对性强", "passed": all_content.count("方案") >= 2, "evidence": "包含多个方案"})
    results.append({"text": "包含优先级评估", "passed": "优先级" in all_content, "evidence": "包含优先级"})
    results.append({"text": "提供了学习路径", "passed": "论文" in all_content, "evidence": "包含学习资源"})
    
    return results

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("用法: python grade_outputs.py <测试类型> <输出目录>")
        sys.exit(1)
    
    test_type, output_dir = sys.argv[1], sys.argv[2]
    
    if test_type == "rag-chatbot":
        results = grade_rag_chatbot(output_dir)
    elif test_type == "nextjs-ai":
        results = grade_nextjs_ai(output_dir)
    elif test_type == "recommendation-system":
        results = grade_recommendation_system(output_dir)
    else:
        print(f"未知测试类型: {test_type}")
        sys.exit(1)
    
    print(json.dumps({"expectations": results}, ensure_ascii=False, indent=2))
