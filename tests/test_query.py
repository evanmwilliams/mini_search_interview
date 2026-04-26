from pathlib import Path

from mini_search.index import load_index
from mini_search.query import (
    PhraseClause,
    TermClause,
    parse_query,
    search,
)


# ---------- parse_query ----------


def test_parse_bare_terms():
    assert parse_query("apples bananas") == [
        TermClause(term="apples"),
        TermClause(term="bananas"),
    ]


def test_parse_extracts_phrase():
    assert parse_query('"apples and bananas"') == [
        PhraseClause(terms=("apples", "and", "bananas")),
    ]


def test_parse_mixes_phrase_and_terms():
    clauses = parse_query('"quick brown fox" lazy')
    assert clauses == [
        PhraseClause(terms=("quick", "brown", "fox")),
        TermClause(term="lazy"),
    ]


def test_parse_lowercases_via_tokenizer():
    assert parse_query("APPLES") == [TermClause(term="apples")]


def test_parse_empty_returns_empty():
    assert parse_query("") == []
    assert parse_query("   ") == []


# ---------- search: matching ----------


def _paths(results) -> list[str]:
    return [r.path for r in results]


def test_single_term_returns_matching_docs(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    results = search(idx, "apples")
    assert set(_paths(results)) == {"apples.txt", "fruit_salad.txt", "cooking.txt"}


def test_implicit_and_intersects_docs(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    results = search(idx, "apples bananas")
    assert _paths(results) == ["fruit_salad.txt"]


def test_two_word_phrase_match(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    results = search(idx, '"quick brown"')
    assert _paths(results) == ["quick_fox.txt"]


def test_three_word_phrase_match(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    results = search(idx, '"apples and bananas"')
    assert _paths(results) == ["fruit_salad.txt"]


def test_phrase_does_not_match_separated_words(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    # Both terms appear in fruit_salad.txt but not adjacently.
    results = search(idx, '"apples bananas"')
    assert _paths(results) == []


def test_query_is_case_insensitive(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    results = search(idx, "APPLES")
    assert set(_paths(results)) == {"apples.txt", "fruit_salad.txt", "cooking.txt"}


def test_query_with_trailing_punctuation(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    # The query parser must tolerate trailing punctuation on terms.
    results = search(idx, "apples.")
    assert set(_paths(results)) == {"apples.txt", "fruit_salad.txt", "cooking.txt"}


def test_query_with_no_results(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    assert search(idx, "rutabaga") == []


def test_empty_query_returns_no_results(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    assert search(idx, "") == []


# ---------- search: ranking ----------


def test_higher_term_frequency_ranks_higher(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    results = search(idx, "apples")
    # apples.txt mentions "apples" 3 times in 12 tokens; fruit_salad.txt once
    # in 9 tokens. apples.txt should rank first.
    assert _paths(results)[0] == "apples.txt"


def test_rare_terms_increase_score(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    # "jeopardize" appears in exactly one doc -> high idf -> top result.
    results = search(idx, "jeopardize")
    assert _paths(results) == ["pangram_two.txt"]
    assert results[0].score > 0


# ---------- search: more anchor tests ----------


def test_query_finds_apostrophe_terms(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    assert _paths(search(idx, "it's")) == ["notes.txt"]
    assert _paths(search(idx, "don't")) == ["notes.txt"]


def test_phrase_repeated_in_doc_returns_one_result(indexed_corpus: Path):
    # apples.txt: "Apples are red. Apples are sweet..." -> "apples are" appears twice.
    idx = load_index(indexed_corpus)
    results = search(idx, '"apples are"')
    paths = _paths(results)
    assert paths.count("apples.txt") == 1


def test_two_phrases_in_one_query(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    results = search(idx, '"apples and" "fruit salad"')
    assert _paths(results) == ["fruit_salad.txt"]


def test_phrase_with_unknown_term_returns_no_results(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    assert search(idx, '"apples martian"') == []


def test_search_respects_limit(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    full = search(idx, "in")
    assert len(full) >= 3
    limited = search(idx, "in", limit=2)
    assert len(limited) == 2


def test_empty_doc_is_not_in_any_search(indexed_corpus: Path):
    idx = load_index(indexed_corpus)
    for term in ("the", "apples", "cherry"):
        assert all(r.path != "empty.txt" for r in search(idx, term))
