"""Boundary-aware term matching over lowercased text.

Whole-word matching means "trust" does not fire inside "entrust"/"distrust".
Terms registered as *stems* (via ``Config.stem_terms``) match word-initially
with no trailing boundary, so "reflexiv" also matches "reflexivity".
"""

from __future__ import annotations

import re

_TERM_PATTERN_CACHE: dict[tuple[str, bool], re.Pattern] = {}


def term_pattern(term: str, is_stem: bool = False) -> re.Pattern:
    key = (term, is_stem)
    pat = _TERM_PATTERN_CACHE.get(key)
    if pat is None:
        # \b anchors the start of a word; escape so hyphens/spaces are literal.
        body = r"\b" + re.escape(term)
        if not is_stem:
            body += r"\b"
        pat = re.compile(body)
        _TERM_PATTERN_CACHE[key] = pat
    return pat


def count_terms(text: str, terms: list[str], stem_terms: set[str]) -> int:
    total = 0
    for term in terms:
        total += len(term_pattern(term, term in stem_terms).findall(text))
    return total
