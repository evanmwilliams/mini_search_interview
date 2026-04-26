"""Tokenization shared by the indexer and the query parser.

Both paths must agree on what counts as a term so that what you index is what
you can later find.
"""

from __future__ import annotations

import re

# A token is a run of letters/digits, optionally containing a single internal
# apostrophe (so "it's" and "don't" survive as one token). Surrounding
# punctuation is dropped.
_TOKEN_RE = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)?")


def tokenize(text: str) -> list[str]:
    return _TOKEN_RE.findall(text.lower())
