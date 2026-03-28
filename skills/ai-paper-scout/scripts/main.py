#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config_loader import load_config, validate_config
from search_papers import search_all_parallel, deduplicate_papers, search_github_repo
from score_papers import score_paper, generate_recommendation_reason
from extract_pdf import get_paper_fulltext, validate_fulltext
from project_analyzer import analyze_project
from memory_manager import save_analysis, load_analysis, compare_analysis
from document_generator import generate_three_documents
from cache_manager import load_cache, save_cache, is_recommended, add_to_cache
from format_digest import format_digest
from datetime import datetime


def main():
    parser = argparse.ArgumentParser(description='AI Paper Scout')
    parser.add_argument('--keywords', help='搜索关键词（可选，默认自动分析）')
    parser.add_argument('--project', help='项目名称（可选，默认使用当前目录名）')
    parser.add_argument('--max-results', type=int, default=10, help='最大结果数')
    parser.add_argument('--weekly-digest', action='store_true', help='生成周报模式')
    parser.add_argument('--min-score', type=int, default=60, help='最低总分阈值')
    parser.add_argument('--min-relevance', type=int, default=35, help='最低相关性阈值')
    args = parser.parse_args()

    config = load_config()
    validate_config(config)

    # 确定项目名称
    project_root = Path.cwd()
    project_name = args.project or project_root.name

    print(f"🔍 项目: {project_name}")
    print(f"📂 路径: {project_root}")

    # Step 1: 项目分析
    print("\n📊 分析项目...")
    analysis = analyze_project(str(project_root), config['anthropic_api_key'])

    # Step 2: 记忆比对
    old_analysis = load_analysis(project_name)
    is_same, diffs = compare_analysis(old_analysis, analysis)

    if is_same:
        print("✅ 分析结果与上次一致")
        confirm = input("直接使用上次的分析结果？(y/n): ").strip().lower()
        if confirm != 'y':
            is_same = False

    # Step 3: 用户确认
    if not is_same:
        print("\n📋 项目分析结果：")
        print(f"\n痛点：")
        for p in analysis['pain_points']:
            print(f"  - {p}")
        print(f"\n需求：")
        for r in analysis['requirements']:
            print(f"  - {r}")
        print(f"\n搜索关键词：{', '.join(analysis['keywords'])}")

        confirm = input("\n确认分析结果？(y/n/edit): ").strip().lower()
        if confirm == 'n':
            print("❌ 已取消")
            return
        elif confirm == 'edit':
            print("💡 请手动编辑 memory/project_analysis.json 后重新运行")
            return

        # 保存分析结果
        save_analysis(project_name, analysis)
        print("✅ 分析结果已保存")

    keywords = args.keywords.split(',') if args.keywords else analysis['keywords']
    project_context = analysis['context']

    # Step 4: 搜索论文
    cache = load_cache(project_name)
    print(f"\n🔍 搜索关键词: {', '.join(keywords)}")
    print("📚 并行搜索 4 个数据源...")
    all_papers = search_all_parallel(' '.join(keywords), max_results=args.max_results)

    all_papers = deduplicate_papers(all_papers)
    print(f"✅ 去重后: {len(all_papers)} 篇")

    new_papers = [p for p in all_papers if not is_recommended(p, cache)]
    print(f"📌 新论文: {len(new_papers)} 篇")

    # Step 5: 验证正文
    print("\n📄 验证正文完整性...")
    validated_papers = []
    for paper in new_papers:
        fulltext = get_paper_fulltext(paper)
        is_valid, reason = validate_fulltext(fulltext)

        if not is_valid:
            print(f"  ⚠️  跳过（{reason}）: {paper['title'][:50]}...")
            continue

        paper['fulltext'] = fulltext
        validated_papers.append(paper)

    print(f"✅ 正文完整: {len(validated_papers)} 篇")

    # Step 6: 深度评分
    print("\n⭐ 深度评分（带项目上下文）...")
    for paper in validated_papers:
        github_repo = search_github_repo(paper, config.get('github_token'))
        if github_repo:
            paper['github'] = github_repo

        scores = score_paper(paper, config['anthropic_api_key'], project_context, github_repo)
        paper['score'] = scores['total']
        paper['score_breakdown'] = scores

        if scores['total'] >= args.min_score:
            paper['reason'] = generate_recommendation_reason(paper, keywords, config['anthropic_api_key'])

        print(f"  {paper['title'][:50]}... -> {scores['total']}/100 (相关性:{scores['relevance']}/50)")

    # 过滤：总分 >= min_score 且 相关性 >= min_relevance
    filtered = [
        p for p in validated_papers
        if p['score'] >= args.min_score and p['score_breakdown']['relevance'] >= args.min_relevance
    ]
    print(f"\n✅ 高质量论文: {len(filtered)} 篇 (总分≥{args.min_score}, 相关性≥{args.min_relevance})")

    if len(filtered) == 0:
        print("\n⚠️  没有找到符合要求的论文")
        return

    # 缓存高分论文
    for paper in filtered:
        add_to_cache(paper, cache)
    save_cache(project_name, cache)

    # Step 7: 生成三文档
    output_dir = Path(__file__).parent.parent / "output" / project_name / "papers"
    print(f"\n📝 生成三文档到: {output_dir}")

    for i, paper in enumerate(filtered, 1):
        print(f"\n[{i}/{len(filtered)}] {paper['title'][:50]}...")
        paths = generate_three_documents(paper, project_context, output_dir, config['anthropic_api_key'])
        print(f"  ✓ 英文: {Path(paths['en']).name}")
        print(f"  ✓ 中文: {Path(paths['cn']).name}")
        print(f"  ✓ 落地: {Path(paths['landing']).name}")

    print(f"\n🎉 完成！共生成 {len(filtered)} 篇论文（每篇3份文档）")

    # 周报模式
    if args.weekly_digest:
        digest = format_digest(filtered, project_name)
        digest_file = output_dir.parent / f"digest-{datetime.now().strftime('%Y-%m-%d')}.md"
        digest_file.write_text(digest, encoding='utf-8')
        print(f"\n📬 周报已生成: {digest_file}")


if __name__ == '__main__':
    main()
