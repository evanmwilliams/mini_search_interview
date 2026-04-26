"""Prefix search extension — implement during the followup round.

Move this file into ``mini_search/`` (alongside ``query.py``) to start.
"""

from __future__ import annotations

from mini_search.index import Index
from mini_search.query import Result


def search_prefix(index: Index, prefix: str, limit: int = 10) -> list[Result]:
    """Return all docs containing a term starting with ``prefix``.

    Results are ranked by the sum of tf-idf scores over every matching term
    that each document contains, then sorted descending by score (ties break
    alphabetically by path), and truncated to ``limit``.

    Performance constraint: prefix lookup must run in ``O(|prefix| + k)``
    where ``k`` is the number of matched terms — *not* ``O(V)`` over the full
    vocabulary. Choose an appropriate data structure.

    Examples:
        >>> # Given an index built over a corpus containing "apple" and "apples":
        >>> [r.path for r in search_prefix(index, "app")]
        ['apples.txt', 'fruit_salad.txt', 'cooking.txt']

        >>> search_prefix(index, "zzzz")
        []
    """
    raise NotImplementedError
