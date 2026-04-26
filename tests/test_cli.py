from pathlib import Path

from mini_search.cli import main


def test_index_then_search_end_to_end(corpus: Path, capsys):
    main(["index", str(corpus)])
    out = capsys.readouterr().out
    assert "Indexed 9 docs" in out

    main(["search", "apples", "--path", str(corpus)])
    out = capsys.readouterr().out
    lines = [line for line in out.splitlines() if line.strip()]
    paths = [line.split("\t")[1] for line in lines]
    assert "apples.txt" in paths
    assert "fruit_salad.txt" in paths


def test_search_with_no_matches_prints_placeholder(indexed_corpus: Path, capsys):
    main(["search", "rutabaga", "--path", str(indexed_corpus)])
    assert "(no results)" in capsys.readouterr().out
