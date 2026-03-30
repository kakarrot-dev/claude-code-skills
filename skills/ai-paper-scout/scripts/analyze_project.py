#!/usr/bin/env python3
"""
分析项目技术栈的辅助脚本
"""

import json
import os
import re
import sys
from pathlib import Path


# AI/ML 库关键词映射
AI_KEYWORDS = {
    "torch": "PyTorch", "pytorch": "PyTorch",
    "tensorflow": "TensorFlow", "tf-": "TensorFlow",
    "langchain": "LangChain", "@langchain": "LangChain",
    "openai": "OpenAI SDK",
    "transformers": "Hugging Face Transformers",
    "diffusers": "Hugging Face Diffusers",
    "anthropic": "Anthropic SDK",
    "llama-index": "LlamaIndex", "llama_index": "LlamaIndex",
    "chromadb": "ChromaDB", "chroma": "ChromaDB",
    "pinecone": "Pinecone",
    "weaviate": "Weaviate",
    "qdrant": "Qdrant",
    "sentence-transformers": "Sentence Transformers",
    "vllm": "vLLM",
    "ray": "Ray",
    "mlflow": "MLflow",
    "wandb": "Weights & Biases",
    "scikit-learn": "scikit-learn", "sklearn": "scikit-learn",
    "pandas": "pandas",
    "numpy": "numpy",
    "scipy": "scipy",
    "keras": "Keras",
    "jax": "JAX",
}

DB_KEYWORDS = {
    "redis": "Redis", "ioredis": "Redis",
    "mongodb": "MongoDB", "mongoose": "MongoDB", "pymongo": "MongoDB",
    "postgres": "PostgreSQL", "pg": "PostgreSQL", "psycopg": "PostgreSQL",
    "mysql": "MySQL", "pymysql": "MySQL",
    "sqlite": "SQLite",
    "elasticsearch": "Elasticsearch",
    "kafka": "Kafka",
    "rabbitmq": "RabbitMQ", "amqplib": "RabbitMQ",
    "prisma": "Prisma",
    "sqlalchemy": "SQLAlchemy",
    "typeorm": "TypeORM",
    "drizzle": "Drizzle ORM",
    "supabase": "Supabase",
}


def _match_keywords(dep_name, keyword_map):
    """匹配依赖名到已知库"""
    dep_lower = dep_name.lower()
    for keyword, lib in keyword_map.items():
        if keyword in dep_lower:
            return lib
    return None


def _add_unique(lst, item):
    if item and item not in lst:
        lst.append(item)


def _parse_package_json(path, result):
    """解析 package.json"""
    with open(path) as f:
        data = json.load(f)
    _add_unique(result["languages"], "JavaScript/TypeScript")

    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}

    framework_map = {
        "react": "React", "vue": "Vue", "next": "Next.js",
        "nuxt": "Nuxt.js", "svelte": "Svelte", "@sveltejs/kit": "SvelteKit",
        "express": "Express", "fastify": "Fastify", "hono": "Hono",
        "@nestjs/core": "NestJS", "koa": "Koa",
        "electron": "Electron", "tauri": "Tauri",
        "react-native": "React Native", "expo": "Expo",
    }

    for dep_name, version in deps.items():
        # 框架
        for key, fw in framework_map.items():
            if dep_name == key or dep_name.startswith(f"{key}/"):
                ver_str = version.replace("^", "").replace("~", "").split(".")[0]
                _add_unique(result["frameworks"], f"{fw} {ver_str}" if ver_str.isdigit() else fw)
        # AI 库
        matched = _match_keywords(dep_name, AI_KEYWORDS)
        _add_unique(result["ai_libraries"], matched)
        # 数据库
        matched = _match_keywords(dep_name, DB_KEYWORDS)
        _add_unique(result["databases"], matched)


def _parse_python_deps(lines, result):
    """解析 Python 依赖行列表"""
    _add_unique(result["languages"], "Python")

    framework_keywords = {
        "django": "Django", "fastapi": "FastAPI", "flask": "Flask",
        "starlette": "Starlette", "streamlit": "Streamlit",
        "gradio": "Gradio", "celery": "Celery",
    }

    for raw_line in lines:
        line = raw_line.strip().lower()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        # 去掉版本号
        dep = re.split(r'[>=<!\[\];]', line)[0].strip()

        for key, fw in framework_keywords.items():
            if key in dep:
                _add_unique(result["frameworks"], fw)
        matched = _match_keywords(dep, AI_KEYWORDS)
        _add_unique(result["ai_libraries"], matched)
        matched = _match_keywords(dep, DB_KEYWORDS)
        _add_unique(result["databases"], matched)


def _parse_requirements_txt(path, result):
    with open(path) as f:
        _parse_python_deps(f.readlines(), result)


def _parse_pyproject_toml(path, result):
    """简易解析 pyproject.toml 的依赖（不依赖 toml 库）"""
    with open(path) as f:
        content = f.read()
    _add_unique(result["languages"], "Python")

    # 提取 dependencies 数组中的包名
    dep_lines = re.findall(r'"([a-zA-Z0-9_-]+)[>=<\[!]?[^"]*"', content)
    _parse_python_deps(dep_lines, result)


def _parse_setup_py(path, result):
    """从 setup.py 提取 install_requires"""
    with open(path) as f:
        content = f.read()
    _add_unique(result["languages"], "Python")

    deps = re.findall(r'["\']([a-zA-Z0-9_-]+)[>=<\[!]?[^"\']*["\']', content)
    _parse_python_deps(deps, result)


def _parse_go_mod(path, result):
    _add_unique(result["languages"], "Go")
    with open(path) as f:
        for line in f:
            line = line.strip()
            if "gin-gonic" in line:
                _add_unique(result["frameworks"], "Gin")
            if "gorilla/mux" in line:
                _add_unique(result["frameworks"], "Gorilla Mux")
            if "go-redis" in line:
                _add_unique(result["databases"], "Redis")
            if "pgx" in line or "pq" in line:
                _add_unique(result["databases"], "PostgreSQL")


def _parse_cargo_toml(path, result):
    _add_unique(result["languages"], "Rust")
    with open(path) as f:
        content = f.read()
    if "actix" in content:
        _add_unique(result["frameworks"], "Actix Web")
    if "axum" in content:
        _add_unique(result["frameworks"], "Axum")
    if "tokio" in content:
        _add_unique(result["frameworks"], "Tokio")


def _parse_pom_xml(path, result):
    _add_unique(result["languages"], "Java")
    with open(path) as f:
        content = f.read().lower()
    if "spring-boot" in content:
        _add_unique(result["frameworks"], "Spring Boot")
    if "spring-cloud" in content:
        _add_unique(result["frameworks"], "Spring Cloud")
    if "mybatis" in content:
        _add_unique(result["frameworks"], "MyBatis")


def _parse_build_gradle(path, result):
    _add_unique(result["languages"], "Java/Kotlin")
    with open(path) as f:
        content = f.read().lower()
    if "spring-boot" in content:
        _add_unique(result["frameworks"], "Spring Boot")
    if "ktor" in content:
        _add_unique(result["frameworks"], "Ktor")


def _parse_composer_json(path, result):
    _add_unique(result["languages"], "PHP")
    with open(path) as f:
        data = json.load(f)
    deps = data.get("require", {})
    if "laravel/framework" in deps:
        _add_unique(result["frameworks"], "Laravel")
    if "symfony/framework-bundle" in deps:
        _add_unique(result["frameworks"], "Symfony")


def _parse_gemfile(path, result):
    _add_unique(result["languages"], "Ruby")
    with open(path) as f:
        content = f.read().lower()
    if "rails" in content:
        _add_unique(result["frameworks"], "Ruby on Rails")


def analyze_project(project_path):
    """分析项目技术栈"""
    result = {
        "languages": [],
        "frameworks": [],
        "ai_libraries": [],
        "databases": [],
        "deployment": []
    }

    p = Path(project_path)

    # 依赖文件解析器映射
    parsers = {
        "package.json": _parse_package_json,
        "requirements.txt": _parse_requirements_txt,
        "pyproject.toml": _parse_pyproject_toml,
        "setup.py": _parse_setup_py,
        "go.mod": _parse_go_mod,
        "Cargo.toml": _parse_cargo_toml,
        "pom.xml": _parse_pom_xml,
        "build.gradle": _parse_build_gradle,
        "build.gradle.kts": _parse_build_gradle,
        "composer.json": _parse_composer_json,
        "Gemfile": _parse_gemfile,
    }

    for filename, parser in parsers.items():
        filepath = p / filename
        if filepath.exists():
            try:
                parser(filepath, result)
            except Exception as e:
                print(f"解析 {filename} 失败: {e}", file=sys.stderr)

    # 部署配置检测
    deploy_checks = {
        "Dockerfile": "Docker",
        "docker-compose.yml": "Docker Compose",
        "docker-compose.yaml": "Docker Compose",
        ".github/workflows": "GitHub Actions",
        "serverless.yml": "Serverless Framework",
        "vercel.json": "Vercel",
        "netlify.toml": "Netlify",
        "fly.toml": "Fly.io",
        "render.yaml": "Render",
    }
    for path_str, name in deploy_checks.items():
        if (p / path_str).exists():
            _add_unique(result["deployment"], name)
    # 目录检测
    for dir_name in ["k8s", "kubernetes", "helm"]:
        if (p / dir_name).exists():
            _add_unique(result["deployment"], "Kubernetes")

    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python analyze_project.py <项目路径>")
        sys.exit(1)

    path = sys.argv[1]
    result = analyze_project(path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
