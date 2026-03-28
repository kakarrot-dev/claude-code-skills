#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config_loader import load_config, validate_config
from search_papers import search_arxiv, search_semantic_scholar, deduplicate_papers, search_github_repo
from score_papers import score_paper, generate_recommendation_reason
from translate_paper import translate_content, generate_markdown
from extract_keywords import extract_keywords
from cache_manager import load_cache, save_cache, is_recommended, add_to_cache
from format_digest import format_digest
from datetime import datetime

def main():
    parser = argparse.ArgumentParser(description='AI Paper Scout')
    parser.add_argument('--keywords', required=True, help='搜索关键词（或 auto 自动提取）')
    parser.add_argument('--project', default='boss-agi', help='项目名称')
    parser.add_argument('--max-results', type=int, default=10, help='最大结果数')
    parser.add_argument('--weekly-digest', action='store_true', help='生成周报模式')
    parser.add_argument('--min-score', type=int, default=60, help='最低分数阈值')
    args = parser.parse_args()

    config = load_config()
    validate_config(config)

    # 提取项目关键词
    print(f"🔍 分析项目: {args.project}")
    keywords = extract_keywords(f"./{args.project}", config['anthropic_api_key']) if args.keywords == "auto" else [args.keywords]
    print(f"关键词: {', '.join(keywords)}")

    # 加载推荐缓存
    cache = load_cache(args.project)

    print(f"\n🔍 搜索关键词: {' '.join(keywords)}")

    # 搜索论文
    print("\n📚 搜索 arXiv...")
    arxiv_papers = search_arxiv(' '.join(keywords), max_results=args.max_results)
    print(f"找到 {len(arxiv_papers)} 篇")

    print("\n📚 搜索 Semantic Scholar...")
    ss_papers = search_semantic_scholar(' '.join(keywords), max_results=args.max_results)
    print(f"找到 {len(ss_papers)} 篇")

    # 去重
    all_papers = deduplicate_papers(arxiv_papers + ss_papers)
    print(f"\n✅ 去重后: {len(all_papers)} 篇")

    # 过滤已推荐
    new_papers = [p for p in all_papers if not is_recommended(p, cache)]
    print(f"📌 新论文: {len(new_papers)} 篇")

    # 打分
    print("\n⭐ 评分中...")
    for paper in new_papers:
        # 搜索 GitHub 仓库
        github_repo = search_github_repo(paper, config.get('github_token'))
        if github_repo:
            paper['github'] = github_repo
            print(f"  🔗 找到代码: {github_repo['url']}")

        # 4 维度打分
        scores = score_paper(paper, config['anthropic_api_key'], github_repo)
        paper['score'] = scores['total']
        paper['score_breakdown'] = scores

        # 生成推荐理由
        if scores['total'] >= 60:
            paper['reason'] = generate_recommendation_reason(paper, keywords, config['anthropic_api_key'])

        print(f"  {paper['title'][:60]}... -> {scores['total']}/100")

    # 过滤低分
    filtered = [p for p in new_papers if p['score'] >= args.min_score]
    print(f"\n✅ 过滤后: {len(filtered)} 篇")

    # 更新缓存
    for paper in filtered:
        add_to_cache(paper, cache)
    save_cache(args.project, cache)

    # 翻译并生成文档
    output_dir = Path(__file__).parent.parent / "output" / args.project / "papers"
    print(f"\n📝 生成文档到: {output_dir}")

    for paper in filtered:
        translate_fn = lambda text: translate_content(text, config['anthropic_api_key'])
        file_path = generate_markdown(paper, output_dir, translate_fn)
        print(f"  ✓ {Path(file_path).name}")

    print(f"\n🎉 完成！共生成 {len(filtered)} 篇论文文档")

    # 周报模式
    if args.weekly_digest:
        digest = format_digest(filtered, args.project)
        digest_file = output_dir.parent / f"digest-{datetime.now().strftime('%Y-%m-%d')}.md"
        digest_file.write_text(digest, encoding='utf-8')
        print(f"\n📬 周报已生成: {digest_file}")

if __name__ == '__main__':
    main()
