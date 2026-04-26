from pathlib import Path

from mini_search.index import (
    INDEX_DIR_NAME,
    build_index,
    load_index,
    save_index,
)


def test_finds_all_txt_files(corpus: Path):
    idx = build_index(corpus)
    paths = {meta["path"] for meta in idx.docs.values()}
    assert paths == {
        "apples.txt",
        "bananas.txt",
        "cooking.txt",
        "empty.txt",
        "fruit_salad.txt",
        "notes.txt",
        str(Path("nested") / "recipes.txt"),
        "pangram_two.txt",
        "quick_fox.txt",
    }


def test_subdirectory_files_are_indexed(corpus: Path):
    idx = build_index(corpus)
    names = {Path(meta["path"]).name for meta in idx.docs.values()}
    assert "recipes.txt" in names


def test_index_is_deterministic(corpus: Path):
    idx1 = build_index(corpus)
    idx2 = build_index(corpus)
    assert idx1.docs == idx2.docs
    assert idx1.postings == idx2.postings


def test_empty_document_indexed_with_zero_length(corpus: Path):
    idx = build_index(corpus)
    empty_id = next(
        doc_id for doc_id, meta in idx.docs.items() if meta["path"] == "empty.txt"
    )
    assert idx.docs[empty_id]["length"] == 0


def test_reindex_reflects_changed_content(corpus: Path):
    from mini_search.index import save_index, load_index
    from mini_search.query import search

    new_file = corpus / "dynamic.txt"
    new_file.write_text("alpha beta gamma\n", encoding="utf-8")
    save_index(build_index(corpus), corpus)
    first = search(load_index(corpus), "alpha")
    assert [r.path for r in first] == ["dynamic.txt"]

    new_file.write_text("delta epsilon\n", encoding="utf-8")
    save_index(build_index(corpus), corpus)
    second_alpha = search(load_index(corpus), "alpha")
    second_delta = search(load_index(corpus), "delta")
    assert second_alpha == []
    assert [r.path for r in second_delta] == ["dynamic.txt"]


def test_records_term_positions(corpus: Path):
    idx = build_index(corpus)
    fox_doc_id = next(
        doc_id for doc_id, meta in idx.docs.items() if meta["path"] == "quick_fox.txt"
    )
    # "the quick brown fox jumps over the lazy dog"
    #   0    1     2    3    4     5    6   7    8
    assert idx.postings["quick"][fox_doc_id] == [1]
    assert idx.postings["the"][fox_doc_id] == [0, 6]
    assert idx.postings["dog"][fox_doc_id] == [8]


def test_doc_length_is_token_count(corpus: Path):
    idx = build_index(corpus)
    fox_doc_id = next(
        doc_id for doc_id, meta in idx.docs.items() if meta["path"] == "quick_fox.txt"
    )
    assert idx.docs[fox_doc_id]["length"] == 9


def test_save_load_roundtrip(corpus: Path):
    idx = build_index(corpus)
    save_index(idx, corpus)
    reloaded = load_index(corpus)
    assert reloaded.docs == idx.docs
    assert reloaded.postings == idx.postings


def test_skips_index_dir_on_rebuild(corpus: Path):
    idx1 = build_index(corpus)
    save_index(idx1, corpus)
    # Sanity check: a subsequent build must not pick up files inside the
    # persisted index directory.
    assert (corpus / INDEX_DIR_NAME).exists()
    idx2 = build_index(corpus)
    assert idx2.docs == idx1.docs
    assert idx2.postings == idx1.postings
