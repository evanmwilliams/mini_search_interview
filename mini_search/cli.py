"""Command-line entry point: ``mini_search index <dir>`` and ``mini_search search <query>``."""

from __future__ import annotations

import argparse
from pathlib import Path

from .index import build_index, load_index, save_index
from .query import search


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mini_search")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_index = sub.add_parser("index", help="Build an index over a directory")
    p_index.add_argument("path", type=Path)

    p_search = sub.add_parser("search", help="Search a previously indexed directory")
    p_search.add_argument("query")
    p_search.add_argument("--path", type=Path, default=Path.cwd())
    p_search.add_argument("--limit", type=int, default=10)

    args = parser.parse_args(argv)

    if args.cmd == "index":
        idx = build_index(args.path)
        save_index(idx, args.path)
        print(f"Indexed {len(idx.docs)} docs, {len(idx.postings)} terms.")
        return 0

    if args.cmd == "search":
        idx = load_index(args.path)
        results = search(idx, args.query, limit=args.limit)
        if not results:
            print("(no results)")
            return 0
        for r in results:
            print(f"{r.score:.4f}\t{r.path}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
