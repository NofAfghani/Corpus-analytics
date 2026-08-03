"""Configuration for a corpus-analytics run.

All domain-specific knowledge — the concept clusters, the classification
categories, the term/stem lists, the screening rule, stopwords and column
aliases — lives in a YAML file rather than in code, so the same tool can be
pointed at any corpus. See ``examples/best_holmes/analysis.yaml`` for a worked
example, and the project README for the schema.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

# ---------------------------------------------------------------------------
# Built-in defaults for the optional sections. A minimal config need only
# supply ``concept_clusters`` and ``categories``.
# ---------------------------------------------------------------------------

# Column-name candidates in Scopus exports (they vary between exports).
DEFAULT_COLUMN_ALIASES: dict[str, list[str]] = {
    "title": ["Title", "title", "Article Title", "TI"],
    "abstract": ["Abstract", "abstract", "AB"],
    "year": ["Year", "year", "Publication Year", "PY"],
    "source": ["Source title", "Source Title", "source", "Journal", "SO"],
    "authors": ["Authors", "authors", "Author(s)", "AU", "Author full names"],
    "cited_by": ["Cited by", "Cited By", "cited_by", "Citations", "TC"],
    "author_keywords": ["Author Keywords", "author keywords", "DE"],
    "index_keywords": ["Index Keywords", "index keywords", "ID"],
    "doi": ["DOI", "doi"],
}

DEFAULT_EXTRA_STOPWORDS: list[str] = [
    "paper", "study", "article", "research", "findings", "results", "based",
    "using", "used", "use", "approach", "analysis", "data", "abstract",
    "copyright", "elsevier", "rights", "reserved", "author", "authors",
    "purpose", "design", "methodology", "originality", "value", "emerald",
    "taylor", "francis", "springer", "wiley", "sage", "publishing", "ltd",
    "informa", "group", "doi", "org", "https",
]


@dataclass
class ScreeningRule:
    """Boolean relevance rule over concept clusters.

    A paper is flagged when it has at least one hit in *every* cluster named in
    ``require_all`` AND at least one hit in *any* cluster named in
    ``require_any``. An empty list means that half of the rule is vacuously
    satisfied, so a config can use either half alone.
    """

    require_all: list[str] = field(default_factory=list)
    require_any: list[str] = field(default_factory=list)

    def is_active(self) -> bool:
        return bool(self.require_all or self.require_any)


@dataclass
class Config:
    name: str
    concept_clusters: dict[str, list[str]]
    categories: dict[str, list[str]]
    trend_terms: list[str] = field(default_factory=list)
    stem_terms: list[str] = field(default_factory=list)
    mixed_threshold: float = 0.6
    screening: ScreeningRule = field(default_factory=ScreeningRule)
    extra_stopwords: list[str] = field(default_factory=lambda: list(DEFAULT_EXTRA_STOPWORDS))
    # Optional shortlist for the `vocab` stage: {tier name -> corpus keywords
    # judged relevant to the construct}. Purely a reporting grouping - it does
    # not affect the `run` pipeline.
    vocab_screen: dict[str, list[str]] = field(default_factory=dict)
    column_aliases: dict[str, list[str]] = field(
        default_factory=lambda: {k: list(v) for k, v in DEFAULT_COLUMN_ALIASES.items()}
    )

    # -- validation --------------------------------------------------------

    def validate(self) -> None:
        if not self.concept_clusters:
            raise ValueError("config: 'concept_clusters' must define at least one cluster.")
        if not self.categories:
            raise ValueError("config: 'categories' must define at least one category.")
        cluster_names = set(self.concept_clusters)
        referenced = set(self.screening.require_all) | set(self.screening.require_any)
        unknown = referenced - cluster_names
        if unknown:
            raise ValueError(
                "config: screening rule references unknown cluster(s): "
                f"{sorted(unknown)}. Known clusters: {sorted(cluster_names)}."
            )
        reserved = {"mixed", "unclassified"}
        clash = reserved & set(self.categories)
        if clash:
            raise ValueError(
                f"config: category name(s) {sorted(clash)} are reserved "
                "(used for the 'mixed'/'unclassified' labels)."
            )
        if not 0 < self.mixed_threshold <= 1:
            raise ValueError("config: 'mixed_threshold' must be in (0, 1].")
        for tier, terms in self.vocab_screen.items():
            if not isinstance(terms, list):
                raise ValueError(
                    f"config: 'vocab_screen.{tier}' must be a list of terms."
                )


def load_config(path: str | Path) -> Config:
    """Load and validate a YAML analysis config."""
    path = Path(path)
    with open(path, encoding="utf-8") as fh:
        raw = yaml.safe_load(fh) or {}
    if not isinstance(raw, dict):
        raise ValueError(f"{path}: top-level YAML must be a mapping.")

    screening_raw = raw.get("screening") or {}
    screening = ScreeningRule(
        require_all=list(screening_raw.get("require_all", [])),
        require_any=list(screening_raw.get("require_any", [])),
    )

    cfg = Config(
        name=raw.get("name", path.stem),
        concept_clusters={k: list(v) for k, v in (raw.get("concept_clusters") or {}).items()},
        categories={k: list(v) for k, v in (raw.get("categories") or {}).items()},
        trend_terms=list(raw.get("trend_terms", [])),
        stem_terms=list(raw.get("stem_terms", [])),
        mixed_threshold=float(raw.get("mixed_threshold", 0.6)),
        screening=screening,
        extra_stopwords=list(raw.get("extra_stopwords", DEFAULT_EXTRA_STOPWORDS)),
        # Not coerced with list(): a bare string would silently become a list
        # of characters. validate() rejects non-lists instead.
        vocab_screen=dict(raw.get("vocab_screen") or {}),
        column_aliases={
            k: list(v)
            for k, v in (raw.get("column_aliases") or DEFAULT_COLUMN_ALIASES).items()
        },
    )
    cfg.validate()
    return cfg
