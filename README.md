# mini_search

A tiny full-text search engine for local directories. Build an inverted index
over a tree of `.txt` files, then search the index from the command line.

```
$ mini_search index ./notes
Indexed 42 docs, 1873 terms.

$ mini_search search "tuesday meeting" --path ./notes
0.4127  meetings/2024-03-12.txt
0.2413  weekly/march.txt

$ mini_search search '"tuesday at noon"' --path ./notes
0.6019  meetings/2024-03-12.txt
```

## Install

`mini_search` has no third-party runtime dependencies. To run the test suite
you need `pytest`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pip install pytest
```

## Usage

```bash
# Build (or rebuild) an index for a directory. Metadata is written to
# <dir>/.mini_search/.
mini_search index <dir>

# Search a previously-indexed directory.
mini_search search <query> [--path <dir>] [--limit N]
```

Each result line is `score<TAB>relative-path`. Higher scores mean stronger
matches.

## Query syntax

| Query                       | Meaning                                                            |
|-----------------------------|--------------------------------------------------------------------|
| `apples`                    | Docs containing the term "apples".                                 |
| `apples bananas`            | Docs containing **both** "apples" and "bananas" (anywhere).        |
| `"apples and bananas"`      | Docs containing those three words **consecutively, in order**.     |
| `"apples and" bananas`      | Mix of phrase and bare term — both must match.                     |

Queries are case-insensitive. Surrounding punctuation is stripped from terms,
so `apples.` and `Apples` both match the same indexed term.

## Ranking

Documents are ranked by tf-idf with length normalization, summed across every
term and phrase term in the query. Ties break alphabetically by path.

## Layout

```
mini_search/
├── tokenize.py     # shared tokenizer used by both indexer and query parser
├── index.py        # directory walk → inverted index → JSON on disk
├── query.py        # query parser, matcher, and ranker
└── cli.py          # argparse entry point (mini_search ...)

tests/              # pytest suite (unit + integration)
fixtures/corpus/    # small text corpus the tests run against
```

The index is persisted under `<root>/.mini_search/` as two JSON files:

- `postings.json` — `{term: {doc_id: [position, ...]}}`
- `docs.json`     — `{doc_id: {"path": <relative path>, "length": <token count>}}`

## Running tests

```bash
pytest
```

## Extending

Stretch challenges live under `followup/`. They are excluded from the default
`pytest` run; pull a file across when you want to start.
