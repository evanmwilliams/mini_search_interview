"""Query parser, matcher, and ranker.

Query syntax:
  - Bare terms are AND-combined: ``apples bananas`` matches docs containing
    both terms (in any order, any positions).
  - Double-quoted strings are phrase queries: ``"apples and bananas"`` matches
    docs that contain those three terms consecutively in that order.

Ranking is tf-idf with length normalization, summed over all clause terms.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass

from .index import Index
from .tokenize import tokenize


@dataclass(frozen=True)
class Result:
    doc_id: int
    path: str
    score: float


@dataclass(frozen=True)
class TermClause:
    term: str


@dataclass(frozen=True)
class PhraseClause:
    terms: tuple[str, ...]


_PHRASE_RE = re.compile(r'"([^"]*)"')


def parse_query(text: str) -> list:
    """Parse a query string into a list of clauses (AND-combined)."""
    clauses: list = []

    def _capture(match: re.Match) -> str:
        phrase_terms = tokenize(match.group(1))
        if phrase_terms:
            clauses.append(PhraseClause(terms=tuple(phrase_terms)))
        return " "

    rest = _PHRASE_RE.sub(_capture, text)
    for term in tokenize(rest):
        clauses.append(TermClause(term=term))
    return clauses


def _docs_with_term(index: Index, term: str) -> set[int]:
    return set(index.postings.get(term, {}).keys())


def _docs_with_phrase(index: Index, phrase_terms: tuple[str, ...]) -> set[int]:
    if not phrase_terms:
        return set()
    candidates = _docs_with_term(index, phrase_terms[0])
    for term in phrase_terms[1:]:
        candidates &= _docs_with_term(index, term)
    matches: set[int] = set()
    for doc_id in candidates:
        first_positions = index.postings[phrase_terms[0]][doc_id]
        for start in first_positions:
            consecutive = True
            for offset, term in enumerate(phrase_terms[1:], start=1):
                if (start + offset) not in index.postings[term].get(doc_id, []):
                    consecutive = False
                    break
            if consecutive:
                matches.add(doc_id)
                break
    return matches


def _matching_docs(index: Index, clauses: list) -> set[int]:
    if not clauses:
        return set()
    per_clause: list[set[int]] = []
    for clause in clauses:
        if isinstance(clause, TermClause):
            per_clause.append(_docs_with_term(index, clause.term))
        elif isinstance(clause, PhraseClause):
            per_clause.append(_docs_with_phrase(index, clause.terms))
    result = per_clause[0]
    for s in per_clause[1:]:
        result &= s
    return result


def _score(index: Index, doc_id: int, clauses: list) -> float:
    n_docs = len(index.docs)
    doc_length = index.docs[doc_id]["length"] or 1
    score = 0.0
    for clause in clauses:
        terms = (clause.term,) if isinstance(clause, TermClause) else clause.terms
        for term in terms:
            postings = index.postings.get(term, {})
            df = len(postings)
            if df == 0:
                continue
            tf = len(postings.get(doc_id, []))
            if tf == 0:
                continue
            idf = math.log((1 + n_docs) / (1 + df)) + 1
            score += (tf / doc_length) * idf
    return score


def search(index: Index, query: str, limit: int = 10) -> list[Result]:
    clauses = parse_query(query)
    if not clauses:
        return []
    matching = _matching_docs(index, clauses)
    results = [
        Result(
            doc_id=doc_id,
            path=index.docs[doc_id]["path"],
            score=_score(index, doc_id, clauses),
        )
        for doc_id in matching
    ]
    results.sort(key=lambda r: (-r.score, r.path))
    return results[:limit]
