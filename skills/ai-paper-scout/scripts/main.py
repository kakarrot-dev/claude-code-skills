#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from config_loader import load_config, validate_config
from search_papers import search_arxiv, search_semantic_scholar, deduplicate_papers, search_github_repo
from score_papers import score_paper
from translate_paper import translate_content, generate_markdown

def main():
    parser = argparse.ArgumentParser(description='AI Paper Scout')
    parser.add_argument('--keywords', required=True, help='搜索关键词')
    parser.add_argument('--project', default='boss-agi', help='项目名称')
    parser.add_argument('--max-results', type=int, default=10, help='最大结果数')
    args = parser.parse_args()

    config = load_config()
    validate_config(config)

    print(f"🔍 搜索关键词: {args.keywords}")

    # 搜索论文
    print("\n📚 搜索 arXiv...")
    arxiv_papers = search_arxiv(args.keywords, max_results=args.max_results)
    print(f"找到 {len(arxiv_papers)} 篇")

    print("\n📚 搜索 Semantic Scholar...")
    ss_papers = search_semantic_scholar(args.keywords, max_results=args.max_results)
    print(f"找到 {len(ss_papers)} 篇")

    # 去重
    all_papers = deduplicate_papers(arxiv_papers + ss_papers)
    print(f"\n✅ 去重后: {len(all_papers)} 篇")

    # 打分
    print("\n⭐ 评分中...")
    for paper in all_papers:
        # 搜索 GitHub 仓库
        github_repo = search_github_repo(paper, config.get('github_token'))
        if github_repo:
            paper['github'] = github_repo
            print(f"  🔗 找到代码: {github_repo['url']}")

        # 4 维度打分
        scores = score_paper(paper, config['anthropic_api_key'], github_repo)
        paper['score'] = scores['total']
        paper['score_breakdown'] = scores
        print(f"  {paper['title'][:60]}... -> {scores['total']}/100")

    # 过滤低分
    filtered = [p for p in all_papers if p['score'] >= 60]
    print(f"\n✅ 过滤后: {len(filtered)} 篇")

    # 翻译并生成文档
    output_dir = Path(__file__).parent.parent / "output" / args.project / "papers"
    print(f"\n📝 生成文档到: {output_dir}")

    for paper in filtered:
        translate_fn = lambda text: translate_content(text, config['anthropic_api_key'])
        file_path = generate_markdown(paper, output_dir, translate_fn)
        print(f"  ✓ {Path(file_path).name}")

    print(f"\n🎉 完成！共生成 {len(filtered)} 篇论文文档")

if __name__ == '__main__':
    main()
