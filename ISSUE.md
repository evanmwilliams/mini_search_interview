# Some queries return no results when they shouldn't

A user reports that `mini_search` sometimes returns no results for words they
can clearly see in the indexed files. Other queries against the same files
work fine, so the index isn't simply broken — something is going wrong on a
specific class of input.

## Example

The fixture corpus includes `fixtures/corpus/notes.txt`, which contains:

> It's a wonderful day. Don't forget the picnic.

After indexing, searching for some of these words (e.g. `wonderful`,
`picnic`) returns the file as expected. Searching for some of the other words
in the same line returns nothing.

## Your task

Reproduce the bug with a test, then find and fix the underlying cause.

- Add at least one test that captures the bug. Without a test, we have no
  way to know the fix sticks.
- Don't disable, weaken, or skip any existing tests.
- The fix should be a small change in production code, not a workaround in
  the test.
