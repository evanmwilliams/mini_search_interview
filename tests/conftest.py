from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from mini_search.index import build_index, save_index

FIXTURES_CORPUS = Path(__file__).parent.parent / "fixtures" / "corpus"


@pytest.fixture
def corpus(tmp_path: Path) -> Path:
    """A fresh copy of the fixture corpus in a tmp dir."""
    dst = tmp_path / "corpus"
    shutil.copytree(FIXTURES_CORPUS, dst)
    return dst


@pytest.fixture
def indexed_corpus(corpus: Path) -> Path:
    idx = build_index(corpus)
    save_index(idx, corpus)
    return corpus
