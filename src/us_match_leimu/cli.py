import argparse
import sys
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="us-match-leimu",
        description="Match marketplace category IDs to US IDs with Volcengine Knowledge Base API.",
    )
    subparsers = parser.add_subparsers(dest="command")
    run_parser = subparsers.add_parser("run", help="run category matching")
    run_parser.add_argument("--input-dir", default="交付物2/三级类目", help="directory containing categories_XX仅三列_去重.xlsx")
    run_parser.add_argument("--output", default="matched_us_categories.xlsx", help="output Excel file")
    run_parser.add_argument("--cache", default=".cache/matches.json", help="JSON cache file for API results")
    run_parser.add_argument("--limit", type=int, default=None, help="optional maximum rows to process")
    run_parser.add_argument("--include-us", action="store_true", help="also process categories_US仅三列_去重.xlsx")
    run_parser.add_argument("--dry-run", action="store_true", help="write output without calling the API")
    run_parser.set_defaults(func=run_command)
    return parser


def run_command(args: argparse.Namespace) -> int:
    from .pipeline import DryRunClient, JsonCache, run_matching
    from .volc_client import make_client_from_env

    client = DryRunClient() if args.dry_run else make_client_from_env()
    result = run_matching(
        input_dir=Path(args.input_dir),
        output=Path(args.output),
        client=client,
        cache=JsonCache(args.cache),
        limit=args.limit,
        include_us=args.include_us,
    )
    print(
        f"processed={result.processed} matched={result.matched} "
        f"failed={result.failed} output={args.output}"
    )
    return 0 if result.failed == 0 or args.dry_run else 2


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
