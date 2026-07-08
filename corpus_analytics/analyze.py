"""Concept-cluster scoring, screening, and category classification.

The category labels are keyword-heuristic first-pass labels: they support,
not replace, manual coding.
"""

from __future__ import annotations

import pandas as pd

from .config import Config
from .terms import count_terms


def score_clusters(df: pd.DataFrame, config: Config) -> pd.DataFrame:
    stems = set(config.stem_terms)
    for cluster, terms in config.concept_clusters.items():
        df[f"score_{cluster}"] = df["text_lower"].apply(
            lambda t: count_terms(t, terms, stems)
        )

    rule = config.screening
    if rule.is_active():
        flag = pd.Series(True, index=df.index)
        for cluster in rule.require_all:
            flag &= df[f"score_{cluster}"] > 0
        if rule.require_any:
            any_flag = pd.Series(False, index=df.index)
            for cluster in rule.require_any:
                any_flag |= df[f"score_{cluster}"] > 0
            flag &= any_flag
        df["screening_flag"] = flag
    return df


def classify_category(df: pd.DataFrame, config: Config) -> pd.DataFrame:
    """Rule-based first-pass label; intended to support, not replace,
    manual coding in the extraction template."""
    stems = set(config.stem_terms)
    categories = config.categories
    for category, terms in categories.items():
        df[f"hits_{category}"] = df["text_lower"].apply(
            lambda t: count_terms(t, terms, stems)
        )

    threshold = config.mixed_threshold

    def label(row) -> str:
        hits = {c: row[f"hits_{c}"] for c in categories}
        nonzero = {c: h for c, h in hits.items() if h > 0}
        if not nonzero:
            return "unclassified"
        top = max(nonzero, key=nonzero.get)
        top_hits = nonzero[top]
        # "mixed" when a second category is close to the best
        others_close = [
            c for c, h in nonzero.items() if c != top and h >= threshold * top_hits
        ]
        return "mixed" if others_close else top

    df["category_label"] = df.apply(label, axis=1)
    return df
