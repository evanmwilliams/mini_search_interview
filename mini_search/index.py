"""Build, persist, and load the inverted index over a directory of .txt files.

The on-disk layout under ``<root>/.mini_search/`` is two JSON files:

  - ``postings.json``: ``{term: {doc_id: [position, ...]}}``
  - ``docs.json``:     ``{doc_id: {"path": str, "length": int}}``

doc ids are assigned in sorted-path order so that rebuilds are deterministic.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .tokenize import tokenize

INDEX_DIR_NAME = ".mini_search"
POSTINGS_FILE = "postings.json"
DOCS_FILE = "docs.json"


@dataclass
class Index:
    # term -> doc_id -> sorted list of positions
    postings: dict[str, dict[int, list[int]]] = field(default_factory=dict)
    # doc_id -> {"path": str (relative to root), "length": int}
    docs: dict[int, dict] = field(default_factory=dict)


def _iter_text_files(root: Path):
    for path in sorted(root.rglob("*.txt")):
        if not path.is_file():
            continue
        if INDEX_DIR_NAME in path.parts:
            continue
        yield path


def build_index(root: Path) -> Index:
    index = Index()
    for doc_id, path in enumerate(_iter_text_files(root)):
        text = path.read_text(encoding="utf-8", errors="ignore")
        # Normalize apostrophes so they don't split tokens.
        text = text.replace("'", "")
        tokens = tokenize(text)
        index.docs[doc_id] = {
            "path": str(path.relative_to(root)),
            "length": len(tokens),
        }
        for position, term in enumerate(tokens):
            index.postings.setdefault(term, {}).setdefault(doc_id, []).append(position)
    return index


def save_index(index: Index, root: Path) -> None:
    out_dir = root / INDEX_DIR_NAME
    out_dir.mkdir(exist_ok=True)
    serializable_postings = {
        term: {str(doc_id): positions for doc_id, positions in by_doc.items()}
        for term, by_doc in index.postings.items()
    }
    serializable_docs = {str(doc_id): meta for doc_id, meta in index.docs.items()}
    (out_dir / POSTINGS_FILE).write_text(json.dumps(serializable_postings))
    (out_dir / DOCS_FILE).write_text(json.dumps(serializable_docs))


def load_index(root: Path) -> Index:
    in_dir = root / INDEX_DIR_NAME
    raw_postings = json.loads((in_dir / POSTINGS_FILE).read_text())
    raw_docs = json.loads((in_dir / DOCS_FILE).read_text())
    postings = {
        term: {int(doc_id): positions for doc_id, positions in by_doc.items()}
        for term, by_doc in raw_postings.items()
    }
    docs = {int(doc_id): meta for doc_id, meta in raw_docs.items()}
    return Index(postings=postings, docs=docs)
