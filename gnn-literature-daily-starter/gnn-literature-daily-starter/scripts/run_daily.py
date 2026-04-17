from __future__ import annotations

import argparse
import logging
import os
from pathlib import Path

from src.collectors.arxiv import collect_arxiv
from src.collectors.biorxiv import collect_biorxiv
from src.collectors.pubmed import collect_pubmed
from src.common.utils import dump_json, ensure_dir, get_env, load_settings, setup_logging, today_str
from src.delivery.zotero import push_to_zotero
from src.llm.deepseek_client import summarize_articles_with_deepseek
from src.processors.deduplicate import deduplicate_articles
from src.processors.filtering import filter_articles
from src.renderers.markdown import render_markdown_report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="生成深度学习与生物信息学文献日报")
    parser.add_argument("--project-root", default=".", help="项目根目录")
    parser.add_argument("--output-dir", default="output", help="输出目录")
    parser.add_argument("--skip-llm", action="store_true", help="跳过 DeepSeek 总结")
    parser.add_argument("--push-zotero", action="store_true", help="写入 Zotero")
    parser.add_argument("--max-results", type=int, default=None, help="覆盖配置中的每个 query 最大返回数量")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    setup_logging()
    logger = logging.getLogger("run_daily")

    project_root = Path(args.project_root).resolve()
    settings = load_settings(project_root)
    settings_yaml = settings["settings.yaml"]
    queries_yaml = settings["queries.yaml"]
    categories_yaml = settings["categories.yaml"]

    output_dir = (project_root / args.output_dir).resolve()
    ensure_dir(output_dir)

    max_results = args.max_results or settings_yaml["runtime"]["max_results_per_query"]
    timeout = settings_yaml["runtime"]["request_timeout_seconds"]

    env = {
        "NCBI_EMAIL": get_env("NCBI_EMAIL"),
        "NCBI_TOOL": get_env("NCBI_TOOL", "gnn-literature-daily"),
        "NCBI_API_KEY": get_env("NCBI_API_KEY"),
    }

    articles = []

    if settings_yaml["sources"]["pubmed"]["enabled"]:
        articles.extend(
            collect_pubmed(
                queries=queries_yaml["pubmed"],
                days=settings_yaml["project"]["lookback_days"]["pubmed"],
                max_results=max_results,
                env=env,
                timeout=timeout,
            )
        )

    if settings_yaml["sources"]["biorxiv"]["enabled"]:
        articles.extend(
            collect_biorxiv(
                days=settings_yaml["project"]["lookback_days"]["biorxiv"],
                timeout=timeout,
            )
        )

    if settings_yaml["sources"]["arxiv"]["enabled"]:
        articles.extend(
            collect_arxiv(
                queries=queries_yaml["arxiv"],
                max_results=max_results,
                timeout=timeout,
            )
        )

    logger.info("Raw merged articles: %s", len(articles))

    articles = filter_articles(articles, categories_yaml)
    logger.info("After filtering: %s", len(articles))

    articles = deduplicate_articles(articles)
    logger.info("After deduplication: %s", len(articles))

    deepseek_api_key = get_env("DEEPSEEK_API_KEY")
    deepseek_base_url = get_env("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    deepseek_model = get_env("DEEPSEEK_MODEL", "deepseek-chat")

    if not args.skip_llm and deepseek_api_key:
        articles = summarize_articles_with_deepseek(
            articles=articles,
            api_key=deepseek_api_key,
            base_url=deepseek_base_url,
            model=deepseek_model,
            timeout=timeout,
        )
        logger.info("DeepSeek summaries completed for %s articles", len(articles))
    else:
        logger.info("Skip LLM summarization because --skip-llm was set or API key is missing")

    report_date = today_str()
    display_name = get_env("REPORT_TITLE", settings_yaml["project"]["display_name"])
    markdown = render_markdown_report(
        title=display_name,
        report_date=report_date,
        articles=articles,
        top_n=settings_yaml["runtime"]["top_recommendations"],
    )

    report_path = output_dir / f"literature-report-{report_date}.md"
    report_path.write_text(markdown, encoding="utf-8")

    dump_json(
        output_dir / f"literature-report-{report_date}.json",
        [article.__dict__ for article in articles],
    )

    latest_path = output_dir / "latest.md"
    latest_path.write_text(markdown, encoding="utf-8")

    logger.info("Saved report to %s", report_path)

    if args.push_zotero:
        push_to_zotero(
            articles=articles,
            library_type=get_env("ZOTERO_LIBRARY_TYPE", "user"),
            library_id=get_env("ZOTERO_LIBRARY_ID"),
            api_key=get_env("ZOTERO_API_KEY"),
            timeout=timeout,
        )
        logger.info("Pushed selected articles to Zotero")

    logger.info("Done.")


if __name__ == "__main__":
    main()
