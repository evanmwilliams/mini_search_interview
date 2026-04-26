"""Starter test for the prefix-search extension.

Move this file into ``tests/`` once you've moved ``prefix.py`` into the
``mini_search/`` package.
"""

from __future__ import annotations

from pathlib import Path

from mini_search.index import load_index
from mini_search.prefix import search_prefix  # noqa: F401  (only after move)


def test_prefix_app_finds_apple_terms(indexed_corpus: Path):
    """`search_prefix("app")` should match every doc containing "apple" or "apples"."""
    idx = load_index(indexed_corpus)
    results = search_prefix(idx, "app")
    paths = {r.path for r in results}
    # The fixture corpus has "apple" / "apples" in three docs.
    assert {"apples.txt", "fruit_salad.txt", "cooking.txt"} <= paths
