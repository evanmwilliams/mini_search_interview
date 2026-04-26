# Extension: prefix search

Once the bug is fixed and the suite is green, extend the search engine to
support **prefix queries** — searches that match every term starting with a
given prefix.

## Scenario

A user wants to type:

```
$ mini_search search-prefix "app"
```

…and get back every document containing a word that starts with `app`
(`apple`, `apples`, `application`, `appendix`, …), ranked by relevance the
same way the existing `search` command ranks term queries.

## Requirements

Implement `search_prefix` (declared in `followup/prefix.py`) and move it into
the `mini_search/` package. Wire it up to the CLI as a third subcommand,
`search-prefix <prefix>`, mirroring the existing `search` command's flags
(`--path`, `--limit`).

The naive implementation walks the entire vocabulary on every query
(`O(V × |prefix|)` where `V` is the size of the indexed vocabulary). For
large indexes this becomes the dominant cost.

**Constraint:** your implementation should run in `O(|prefix| + k)` per query
amortized, where `k` is the number of matching terms. Pick a data structure
that makes this possible and explain the choice as you build it.

## Ranking

A document's score for a prefix query is the **sum** of its tf-idf scores
over every matched term it contains. So a doc that contains both `apple` and
`apples` should score higher (for `app`) than a doc that contains only one.

## What you're given

- `followup/prefix.py` — the function signature and docstring you need to
  fill in. Move this file into `mini_search/` to start.
- `followup/test_prefix.py` — one starter test. Move this file into `tests/`
  and grow it as you go.

## Stretch (only if time allows)

- Build the prefix data structure **once** at index time and persist it to
  disk alongside `postings.json`, so subsequent `search-prefix` invocations
  don't need to rebuild it.
- Support combining a prefix term with regular query terms, e.g.
  `mini_search search "app* AND bananas"`.
