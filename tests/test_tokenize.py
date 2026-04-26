from mini_search.tokenize import tokenize


def test_lowercases():
    assert tokenize("Hello WORLD") == ["hello", "world"]


def test_splits_on_whitespace_and_punctuation():
    assert tokenize("apples, bananas! and cherries.") == [
        "apples",
        "bananas",
        "and",
        "cherries",
    ]


def test_preserves_internal_apostrophe():
    assert tokenize("it's a banana, don't worry") == [
        "it's",
        "a",
        "banana",
        "don't",
        "worry",
    ]


def test_empty_string_returns_empty_list():
    assert tokenize("") == []


def test_only_punctuation_returns_empty_list():
    assert tokenize("...!?!") == []


def test_digits_are_tokens():
    assert tokenize("Year 2026 was eventful.") == ["year", "2026", "was", "eventful"]
