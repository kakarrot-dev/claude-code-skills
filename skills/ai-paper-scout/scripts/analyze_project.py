#!/usr/bin/env python3
"""
分析项目技术栈的辅助脚本
"""

import json
import os
import sys
from pathlib import Path

def analyze_project(project_path):
    """分析项目技术栈"""
    result = {
        "languages": [],
        "frameworks": [],
        "ai_libraries": [],
        "databases": [],
        "deployment": []
    }

    project_path = Path(project_path)

    # 检查依赖文件
    if (project_path / "package.json").exists():
        result["languages"].append("JavaScript/TypeScript")
        with open(project_path / "package.json") as f:
            data = json.load(f)
            deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}

            if "react" in deps:
                result["frameworks"].append(f"React {deps['react']}")
            if "vue" in deps:
                result["frameworks"].append(f"Vue {deps['vue']}")
            if "next" in deps:
                result["frameworks"].append(f"Next.js {deps['next']}")
            if "@langchain/core" in deps or "langchain" in deps:
                result["ai_libraries"].append("LangChain")
            if "openai" in deps:
                result["ai_libraries"].append("OpenAI SDK")

    if (project_path / "requirements.txt").exists():
        result["languages"].append("Python")
        with open(project_path / "requirements.txt") as f:
            for line in f:
                line = line.strip().lower()
                if "django" in line:
                    result["frameworks"].append("Django")
                if "fastapi" in line:
                    result["frameworks"].append("FastAPI")
                if "flask" in line:
                    result["frameworks"].append("Flask")
                if "torch" in line or "pytorch" in line:
                    result["ai_libraries"].append("PyTorch")
                if "tensorflow" in line:
                    result["ai_libraries"].append("TensorFlow")
                if "langchain" in line:
                    result["ai_libraries"].append("LangChain")
                if "openai" in line:
                    result["ai_libraries"].append("OpenAI SDK")

    if (project_path / "go.mod").exists():
        result["languages"].append("Go")

    if (project_path / "Cargo.toml").exists():
        result["languages"].append("Rust")

    # 检查部署配置
    if (project_path / "Dockerfile").exists():
        result["deployment"].append("Docker")
    if (project_path / "docker-compose.yml").exists():
        result["deployment"].append("Docker Compose")
    if (project_path / "k8s").exists() or (project_path / "kubernetes").exists():
        result["deployment"].append("Kubernetes")

    return result

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python analyze_project.py <项目路径>")
        sys.exit(1)

    path = sys.argv[1]
    result = analyze_project(path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
