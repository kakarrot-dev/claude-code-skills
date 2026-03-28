#!/usr/bin/env python3
import json
from pathlib import Path
from datetime import datetime


MEMORY_FILE = Path(__file__).parent.parent / "memory" / "project_analysis.json"


def save_analysis(project_name, analysis):
    """保存分析结果到记忆"""
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    memory = {}
    if MEMORY_FILE.exists():
        memory = json.loads(MEMORY_FILE.read_text())

    memory[project_name] = {
        "last_updated": datetime.now().isoformat(),
        **analysis
    }

    MEMORY_FILE.write_text(json.dumps(memory, indent=2, ensure_ascii=False))


def load_analysis(project_name):
    """读取历史分析"""
    if not MEMORY_FILE.exists():
        return None

    memory = json.loads(MEMORY_FILE.read_text())
    return memory.get(project_name)


def compare_analysis(old, new):
    """比对两次分析是否一致

    Returns:
        (bool, list): (是否一致, 差异列表)
    """
    if not old:
        return False, ["首次分析"]

    diffs = []

    # 比对关键词
    old_kw = set(old.get('keywords', []))
    new_kw = set(new.get('keywords', []))
    if old_kw != new_kw:
        diffs.append(f"关键词变化: {old_kw} → {new_kw}")

    # 比对痛点
    old_pp = set(old.get('pain_points', []))
    new_pp = set(new.get('pain_points', []))
    if old_pp != new_pp:
        diffs.append(f"痛点变化: {old_pp} → {new_pp}")

    return len(diffs) == 0, diffs
