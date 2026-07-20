"""CLI entry point for the r/vibecoding collection & analysis pipeline.

Flow: fetch (json|arctic) -> save raw -> stats -> LLM (LangGraph) -> report.

Examples
--------
    uv run python main.py --source json --sort hot --limit 50 --provider anthropic
    uv run python main.py --source arctic --limit 500 --after 2024-01-01
    uv run python main.py --from-cache --no-llm            # re-analyze offline
"""

from __future__ import annotations

import argparse
import sys

from src.msk import analyze_stats, config, export, report, storage
from src.msk.fetch import VALID_SOURCES, fetch_posts
from src.msk.llm import analyze as llm_analyze


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Collect and analyze r/vibecoding posts.")
    p.add_argument("--source", choices=VALID_SOURCES, default="json",
                   help="json = recent (public JSON); arctic = historical bulk")
    p.add_argument("--sort", choices=config.VALID_SORTS, default="hot",
                   help="Listing sort for the json source")
    p.add_argument("--limit", type=int, default=50, help="Max posts to fetch")
    p.add_argument("--time-filter", choices=config.VALID_TIME_FILTERS, default="all",
                   help="Time window for json source with --sort top")
    p.add_argument("--after", default=None, help="arctic: ISO date or epoch lower bound")
    p.add_argument("--before", default=None, help="arctic: ISO date or epoch upper bound")
    p.add_argument("--query", default=None, help="arctic: keyword filter")
    p.add_argument("--oldest-first", action="store_true",
                   help="arctic: walk forward from the oldest posts "
                        "(default is newest-first)")
    # Provider selection: --provider openai|anthropic, or the --gpt / --claude
    # shorthands. All three write to the same dest, so they are exclusive.
    prov = p.add_mutually_exclusive_group()
    prov.add_argument("--provider", choices=config.VALID_PROVIDERS,
                      default=config.DEFAULT_PROVIDER, dest="provider",
                      help=f"LLM provider (default: {config.DEFAULT_PROVIDER})")
    prov.add_argument("--gpt", "-gpt", dest="provider", action="store_const",
                      const="openai", help="Shorthand for --provider openai")
    prov.add_argument("--claude", "-claude", dest="provider", action="store_const",
                      const="anthropic", help="Shorthand for --provider anthropic")
    p.add_argument("--model", default=None, help="Override the provider's default model")
    p.add_argument("--from-cache", action="store_true",
                   help="Skip fetching; load the most recent raw JSON")
    p.add_argument("--cache-file", default=None,
                   help="Specific raw JSON to load with --from-cache")
    p.add_argument("--no-llm", action="store_true",
                   help="Skip LLM annotation (stats + report only)")
    p.add_argument("--no-comments", action="store_true",
                   help="Skip fetching comments. Faster, but pass 1 loses the "
                        "commenter replies it needs to tell confirmed root "
                        "causes from community hypotheses.")
    p.add_argument("--comments-per-post", type=int,
                   default=config.COMMENTS_PER_POST,
                   help="Max comments to fetch per thread")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    # --- 1. Collect (or load cache) -------------------------------------
    if args.from_cache:
        posts = storage.load_raw(args.cache_file)
        print(f"[cache] loaded {len(posts)} posts")
    else:
        print(f"[fetch] source={args.source} sort={args.sort} limit={args.limit} ...")
        posts = fetch_posts(
            source=args.source,
            sort=args.sort,
            limit=args.limit,
            time_filter=args.time_filter,
            after=args.after,
            before=args.before,
            query=args.query,
            oldest_first=args.oldest_first,
            with_comments=not args.no_comments and not args.no_llm,
            comments_per_post=args.comments_per_post,
        )
        print(f"[fetch] got {len(posts)} posts")
        if posts:
            raw_path = storage.save_raw(posts, source=args.source, sort=args.sort)
            print(f"[save] {raw_path}")

    if not posts:
        print("No posts collected; nothing to analyze.", file=sys.stderr)
        return 1

    # --- 2. Stats -------------------------------------------------------
    print("[stats] computing quantitative tables ...")
    tables = analyze_stats.run_all(posts)
    csv_paths = analyze_stats.save_tables(tables)
    print(f"[stats] wrote {len(csv_paths)} CSVs to {config.PROCESSED_DIR}")

    # --- 3. Two-pass annotation (LangGraph) -----------------------------
    llm_result: dict = {}
    if args.no_llm:
        print("[llm] skipped (--no-llm)")
    else:
        with_comments = sum(1 for p in posts if p.get("comments"))
        print(f"[llm] provider={args.provider} model={args.model or 'default'} "
              f"| {with_comments}/{len(posts)} threads have comments")
        print("[llm] pass 1: extracting evidence -> pass 2: analyzing incidents ...")
        llm_result = llm_analyze(posts, provider=args.provider, model=args.model)
        n_cards = len(llm_result.get("cards") or [])
        n_inc = len(llm_result.get("analyses") or [])
        print(f"[llm] {n_cards} threads annotated, {n_inc} incidents extracted")

        paths = export.export_all(llm_result)
        for name, path in paths.items():
            print(f"[export] {name} -> {path}")

    # --- 4. Report ------------------------------------------------------
    meta = {
        "source": args.source,
        "sort": args.sort,
        "count": len(posts),
        "provider": args.provider,
        "model": args.model or config.DEFAULT_MODELS.get(args.provider),
    }
    text = report.build_report(tables, llm_result, meta)
    report_path = report.save_report(text)
    print(f"[report] {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
