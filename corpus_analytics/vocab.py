"""Vocabulary discovery: derive candidate terms from the corpus itself.

The concept clusters and categories in an analysis config are, on a first pass,
guesses. This stage inverts the direction of travel: instead of asking "how
often does my word list appear in the corpus?", it asks "what vocabulary does
this corpus actually use, and how much of it is my word list missing?"

Two outputs:

``keyword_frequency.csv``
    Every author/index keyword in the corpus with its **document frequency** —
    the number of papers using it, counted once per paper. The raw evidence.

``screened_terms.csv``
    Only those keywords named in the config's optional ``vocab_screen`` section,
    grouped by whatever tiers that section defines, each carrying its counts and
    a flag for whether the existing concept clusters already match it. This is
    the shortlist for editing the clusters or drafting a database search string.

Relevance judgement is deliberately *not* automated: which corpus terms belong
to your construct is the researcher's call, so it lives in the YAML alongside
the rest of the domain knowledge. This stage supplies the counts that make that
call defensible, and the coverage flag that shows what the current lists miss.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

import pandas as pd

from .config import Config
from .network import normalise_keyword
from .terms import count_terms

KEYWORD_COLUMNS = ("author_keywords", "index_keywords")


def _document_frequency(df: pd.DataFrame, column: str) -> Counter:
    """Papers per keyword. A keyword repeated within one paper counts once."""
    counts: Counter = Counter()
    if column not in df.columns:
        return counts
    for cell in df[column].fillna("").astype(str):
        keywords = {normalise_keyword(k) for k in cell.split(";") if k.strip()}
        counts.update(keywords - {""})
    return counts


def keyword_frequency(df: pd.DataFrame) -> pd.DataFrame:
    """Rank every keyword in the corpus by how many papers use it.

    Author and index keywords are counted separately and reported side by side:
    Scopus indexes only some records, so the two fields have different
    denominators and must not be summed. ``max_papers`` takes the larger of the
    two as a single conservative ranking key.
    """
    n_papers = len(df)
    author = _document_frequency(df, "author_keywords")
    index = _document_frequency(df, "index_keywords")

    rows = []
    for keyword in set(author) | set(index):
        a, i = author.get(keyword, 0), index.get(keyword, 0)
        best = max(a, i)
        rows.append({
            "keyword": keyword,
            "author_kw_papers": a,
            "index_kw_papers": i,
            "max_papers": best,
            "pct_of_corpus": round(100 * best / n_papers, 1) if n_papers else 0.0,
        })

    return pd.DataFrame(rows).sort_values(
        ["max_papers", "keyword"], ascending=[False, True]
    ).reset_index(drop=True)


def screen_terms(freq: pd.DataFrame, config: Config) -> pd.DataFrame:
    """Join the config's ``vocab_screen`` tiers onto the frequency table.

    Terms named in the screen but absent from the corpus are dropped (they have
    no counts to report); the caller is told which. ``in_existing_cluster``
    re-uses the live cluster regexes, so a term already caught indirectly — say
    "evidence-informed policy making", caught by an "evidence-informed policy"
    entry — is correctly reported as covered rather than as a gap.
    """
    all_cluster_terms = [t for terms in config.concept_clusters.values() for t in terms]
    indexed = freq.set_index("keyword")

    rows, missing = [], []
    for tier, terms in config.vocab_screen.items():
        for term in terms:
            key = normalise_keyword(term)
            if key not in indexed.index:
                missing.append(term)
                continue
            record = indexed.loc[key]
            rows.append({
                "tier": tier,
                "keyword": key,
                "author_kw_papers": int(record.author_kw_papers),
                "index_kw_papers": int(record.index_kw_papers),
                "max_papers": int(record.max_papers),
                "pct_of_corpus": float(record.pct_of_corpus),
                "in_existing_cluster": count_terms(
                    key, all_cluster_terms, config.stem_terms
                ) > 0,
            })

    screened = pd.DataFrame(
        rows,
        columns=["tier", "keyword", "author_kw_papers", "index_kw_papers",
                 "max_papers", "pct_of_corpus", "in_existing_cluster"],
    ).sort_values(["tier", "max_papers"], ascending=[True, False])
    screened.attrs["missing"] = missing
    return screened


def run_vocab(df: pd.DataFrame, config: Config, outdir: Path) -> None:
    """Write the frequency table and, if the config defines one, the screen."""
    outdir.mkdir(parents=True, exist_ok=True)

    if not any(col in df.columns for col in KEYWORD_COLUMNS):
        print("No author- or index-keyword column - nothing to derive.")
        return

    freq = keyword_frequency(df)
    freq.to_csv(outdir / "keyword_frequency.csv", index=False)

    for column in KEYWORD_COLUMNS:
        if column in df.columns:
            present = (df[column].fillna("").astype(str).str.strip() != "").sum()
            print(f"{column}: {int(present)}/{len(df)} papers populated.")
    print(f"Wrote keyword_frequency.csv ({len(freq)} unique keywords).")

    if not config.vocab_screen:
        print("No 'vocab_screen' section in the config - skipping the shortlist. "
              "Add one naming the corpus terms relevant to your construct.")
        return

    screened = screen_terms(freq, config)
    screened.to_csv(outdir / "screened_terms.csv", index=False)
    gaps = int((~screened.in_existing_cluster).sum())
    print(f"Wrote screened_terms.csv ({len(screened)} terms across "
          f"{screened.tier.nunique()} tiers; {gaps} not matched by any "
          "existing concept cluster).")
    if screened.attrs["missing"]:
        print(f"  Screened but absent from this corpus: "
              f"{sorted(screened.attrs['missing'])}")
