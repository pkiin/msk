"""CLI for the r/vibecoding collection & analysis pipeline.

Three subcommands let you split the work so you can see how much data you
collected — and the projected LLM cost — before spending anything:

    fetch     collect threads (+comments) -> save raw JSON, print cost estimate
    analyze   load saved raw JSON -> stats + two-pass annotation -> exports
    run       fetch then analyze in one go (the old all-in-one flow)

Typical cost-aware workflow:
    uv run python main.py fetch --last-week           # how many? how much?
    uv run python main.py analyze --gpt               # spend, on the cached data
"""

from __future__ import annotations

import argparse
import sys

from src.msk import analyze_stats, config, estimate, export, report, storage
from src.msk.fetch import VALID_SOURCES, fetch_posts
from src.msk.llm import analyze as llm_analyze


# --- argument groups reused across subcommands ---------------------------

def _add_fetch_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--source", choices=VALID_SOURCES, default="arctic",
                   help="arctic = archive (default); json = public JSON (often blocked)")
    p.add_argument("--sort", choices=config.VALID_SORTS, default="hot",
                   help="Listing sort for the json source")
    p.add_argument("--limit", type=int, default=50, help="Max threads to fetch")
    p.add_argument("--time-filter", choices=config.VALID_TIME_FILTERS, default="all",
                   help="Time window for json source with --sort top")
    p.add_argument("--after", default=None, help="arctic: ISO date or epoch lower bound")
    p.add_argument("--before", default=None, help="arctic: ISO date or epoch upper bound")
    p.add_argument("--last-week", action="store_true",
                   help="arctic: only threads from the last 7 days (sets --after)")
    p.add_argument("--days", type=float, default=None,
                   help="arctic: only threads from the last N days (sets --after)")
    p.add_argument("--query", default=None, help="arctic: keyword filter")
    p.add_argument("--oldest-first", action="store_true",
                   help="arctic: walk forward from the oldest posts")
    p.add_argument("--no-comments", action="store_true",
                   help="Skip fetching comments (pass 1 loses the confirmed-vs-"
                        "hypothesis distinction).")
    p.add_argument("--comments-per-post", type=int, default=config.COMMENTS_PER_POST,
                   help="Max comments to fetch per thread")
    p.add_argument("--min-comments", type=int, default=1,
                   help="Only fetch comments for threads with at least this many "
                        "reported comments (default 1 skips zero-comment threads, "
                        "which have nothing to fetch). Raise it to fetch fewer.")
    p.add_argument("--label", default=None,
                   help="Name the raw file vibecoding_<label>.json (e.g. 2026-06) "
                        "so per-month collections don't overwrite each other")


def _add_provider_args(p: argparse.ArgumentParser) -> None:
    prov = p.add_mutually_exclusive_group()
    prov.add_argument("--provider", choices=config.VALID_PROVIDERS,
                      default=config.DEFAULT_PROVIDER, dest="provider",
                      help=f"LLM provider (default: {config.DEFAULT_PROVIDER})")
    prov.add_argument("--gpt", "-gpt", dest="provider", action="store_const",
                      const="openai", help="Shorthand for --provider openai")
    prov.add_argument("--claude", "-claude", dest="provider", action="store_const",
                      const="anthropic", help="Shorthand for --provider anthropic")
    p.add_argument("--model", default=None, help="Override the provider's default model")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Collect and analyze r/vibecoding posts.")
    sub = p.add_subparsers(dest="command", required=True)

    # fetch -------------------------------------------------------------
    pf = sub.add_parser("fetch", help="Collect threads only, then estimate cost")
    _add_fetch_args(pf)
    _add_provider_args(pf)  # only for choosing which model to price
    pf.add_argument("--no-estimate", action="store_true",
                    help="Skip the cost preview")

    # analyze -----------------------------------------------------------
    pa = sub.add_parser("analyze", help="Analyze already-fetched raw JSON")
    pa.add_argument("--cache-file", default=None,
                    help="Raw JSON to load (default: most recent in data/raw)")
    pa.add_argument("--no-llm", action="store_true",
                    help="Stats + report only, skip the paid annotation passes")
    pa.add_argument("--yes", "-y", action="store_true",
                    help="Skip the cost estimate confirmation prompt")
    _add_provider_args(pa)

    # run (all-in-one) --------------------------------------------------
    pr = sub.add_parser("run", help="Fetch then analyze in one go")
    _add_fetch_args(pr)
    _add_provider_args(pr)
    pr.add_argument("--no-llm", action="store_true", help="Skip annotation passes")

    return p.parse_args(argv)


# --- date resolution -----------------------------------------------------

def _resolve_after(args: argparse.Namespace) -> str | int | None:
    """Turn --last-week / --days into an epoch `after`, else keep --after."""
    if getattr(args, "last_week", False):
        return config.days_ago_epoch(7)
    if getattr(args, "days", None) is not None:
        return config.days_ago_epoch(args.days)
    return args.after


# --- pipeline steps ------------------------------------------------------

def do_fetch(args: argparse.Namespace) -> list[dict]:
    after = _resolve_after(args)
    want_comments = not args.no_comments
    print(f"[fetch] source={args.source} limit={args.limit} "
          f"after={after} comments={want_comments} ...")
    posts = fetch_posts(
        source=args.source,
        sort=args.sort,
        limit=args.limit,
        time_filter=args.time_filter,
        after=after,
        before=args.before,
        query=args.query,
        oldest_first=args.oldest_first,
        with_comments=want_comments,
        comments_per_post=args.comments_per_post,
        min_comments=args.min_comments,
    )
    print(f"[fetch] got {len(posts)} threads")
    if posts:
        raw_path = storage.save_raw(
            posts, source=args.source, sort=args.sort, label=args.label
        )
        print(f"[save] {raw_path}")
    return posts


def do_stats(posts: list[dict]) -> dict:
    print("[stats] computing quantitative tables ...")
    tables = analyze_stats.run_all(posts)
    paths = analyze_stats.save_tables(tables)
    print(f"[stats] wrote {len(paths)} CSVs to {config.PROCESSED_DIR}")
    return tables


def do_annotate(posts: list[dict], args: argparse.Namespace) -> dict:
    with_comments = sum(1 for p in posts if p.get("comments"))
    print(f"[llm] provider={args.provider} model={args.model or 'default'} "
          f"| {with_comments}/{len(posts)} threads have comments")
    print("[llm] pass 1: extracting evidence -> pass 2: analyzing incidents ...")
    result = llm_analyze(posts, provider=args.provider, model=args.model)
    n_cards = len(result.get("cards") or [])
    n_inc = len(result.get("analyses") or [])
    print(f"[llm] {n_cards} threads annotated, {n_inc} incidents extracted")
    for name, path in export.export_all(result).items():
        print(f"[export] {name} -> {path}")
    return result


def do_report(tables: dict, llm_result: dict, args: argparse.Namespace,
              count: int) -> None:
    meta = {
        "source": getattr(args, "source", "cache"),
        "sort": getattr(args, "sort", "-"),
        "count": count,
        "provider": getattr(args, "provider", "-"),
        "model": args.model or config.DEFAULT_MODELS.get(getattr(args, "provider", ""))
        if getattr(args, "provider", None) else "-",
    }
    text = report.build_report(tables, llm_result, meta)
    print(f"[report] {report.save_report(text)}")


def _print_estimate(posts: list[dict], args: argparse.Namespace) -> None:
    model = args.model or config.DEFAULT_MODELS.get(args.provider)
    print(estimate.format_estimate(estimate.estimate_cost(posts, model)))


# --- subcommand handlers -------------------------------------------------

def cmd_fetch(args: argparse.Namespace) -> int:
    posts = do_fetch(args)
    if not posts:
        print("No threads collected.", file=sys.stderr)
        return 1
    if not args.no_estimate:
        _print_estimate(posts, args)
    print("\n다음 단계: uv run python main.py analyze "
          f"--{ 'gpt' if args.provider == 'openai' else 'claude' }")
    return 0


def cmd_analyze(args: argparse.Namespace) -> int:
    posts = storage.load_raw(args.cache_file)
    print(f"[cache] loaded {len(posts)} threads")
    tables = do_stats(posts)

    llm_result: dict = {}
    if args.no_llm:
        print("[llm] skipped (--no-llm)")
    else:
        if not args.yes:
            _print_estimate(posts, args)
            reply = input("\n분석을 진행할까요? [y/N] ").strip().lower()
            if reply not in ("y", "yes"):
                print("중단했습니다. (파일은 그대로 유지됩니다)")
                return 0
        llm_result = do_annotate(posts, args)

    do_report(tables, llm_result, args, len(posts))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    posts = do_fetch(args)
    if not posts:
        print("No threads collected.", file=sys.stderr)
        return 1
    tables = do_stats(posts)
    llm_result: dict = {}
    if args.no_llm:
        print("[llm] skipped (--no-llm)")
    else:
        llm_result = do_annotate(posts, args)
    do_report(tables, llm_result, args, len(posts))
    return 0


_HANDLERS = {"fetch": cmd_fetch, "analyze": cmd_analyze, "run": cmd_run}


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    return _HANDLERS[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
