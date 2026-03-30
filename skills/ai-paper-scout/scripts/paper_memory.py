#!/usr/bin/env python3
"""
论文记忆管理 - 按项目记录已生成的论文，避免重复
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime

MEMORY_DIR = Path.home() / ".claude" / "memory" / "ai-paper-scout"

def get_memory_file(project_path):
    """获取项目的记忆文件路径"""
    MEMORY_DIR.mkdir(exist_ok=True)
    # 使用项目路径的 hash 作为文件名
    project_hash = hashlib.md5(str(project_path).encode()).hexdigest()[:12]
    return MEMORY_DIR / f"{project_hash}.json"

def load_memory(project_path):
    """加载项目的论文记录"""
    memory_file = get_memory_file(project_path)
    if memory_file.exists():
        with open(memory_file) as f:
            return json.load(f)
    return {"project_path": str(project_path), "papers": []}

def save_memory(project_path, memory):
    """保存项目的论文记录"""
    memory_file = get_memory_file(project_path)
    with open(memory_file, 'w') as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)

def paper_id(title, authors):
    """生成论文唯一 ID"""
    key = f"{title}:{','.join(authors[:3])}"
    return hashlib.md5(key.encode()).hexdigest()[:12]

def is_generated(project_path, title, authors):
    """检查论文是否已为该项目生成"""
    memory = load_memory(project_path)
    pid = paper_id(title, authors)
    return any(p['id'] == pid for p in memory['papers'])

def mark_generated(project_path, title, authors, url, filename):
    """标记论文已为该项目生成"""
    memory = load_memory(project_path)
    memory['papers'].append({
        'id': paper_id(title, authors),
        'title': title,
        'authors': authors,
        'url': url,
        'filename': filename,
        'generated_at': datetime.now().isoformat()
    })
    save_memory(project_path, memory)

def filter_new_papers(project_path, papers):
    """过滤出该项目未生成的论文"""
    return [p for p in papers if not is_generated(project_path, p['title'], p.get('authors', []))]

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "list":
        project_path = sys.argv[2]
        memory = load_memory(project_path)
        print(f"项目 {project_path} 已生成 {len(memory['papers'])} 篇论文:")
        for p in memory['papers']:
            print(f"  - {p['title']}")

