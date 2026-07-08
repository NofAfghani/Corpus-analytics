"""Descriptive plots and concept-term trend plot."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from .config import Config
from .terms import term_pattern

# Muted qualitative palette, extended/cycled if a config defines many categories.
_CATEGORY_COLORS = ["#c05b4d", "#d9a441", "#4878a8", "#7a5b8f", "#5b8f6f",
                    "#8f6f5b", "#5b6f8f"]
_UNCLASSIFIED_COLOR = "#999999"


def descriptive_plots(df: pd.DataFrame, config: Config, outdir: Path) -> None:
    if "year" in df.columns and df["year"].notna().any():
        per_year = df["year"].dropna().astype(int).value_counts().sort_index()
        fig, ax = plt.subplots(figsize=(10, 4.5))
        ax.bar(per_year.index, per_year.values, color="#4878a8")
        ax.set_xlabel("Publication year")
        ax.set_ylabel("Papers")
        ax.set_title(f"{config.name}: papers per year")
        fig.tight_layout()
        fig.savefig(outdir / "papers_per_year.png", dpi=200)
        plt.close(fig)

    if "source" in df.columns:
        top_src = df["source"].value_counts().head(15)[::-1]
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.barh(top_src.index.astype(str), top_src.values, color="#4878a8")
        ax.set_xlabel("Papers")
        ax.set_title("Top publication venues")
        fig.tight_layout()
        fig.savefig(outdir / "top_sources.png", dpi=200)
        plt.close(fig)

    order = list(config.categories.keys()) + ["mixed", "unclassified"]
    dist = df["category_label"].value_counts().reindex(order).fillna(0)
    colors = [_CATEGORY_COLORS[i % len(_CATEGORY_COLORS)]
              for i in range(len(config.categories))]
    colors += ["#7a5b8f", _UNCLASSIFIED_COLOR]  # mixed, unclassified
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(dist.index, dist.values, color=colors[:len(dist)])
    ax.set_ylabel("Papers")
    ax.set_title(f"First-pass classification by category ({config.name})")
    fig.tight_layout()
    fig.savefig(outdir / "model_distribution.png", dpi=200)
    plt.close(fig)


def term_trend_plot(df: pd.DataFrame, config: Config, outdir: Path) -> None:
    if not config.trend_terms:
        return
    if "year" not in df.columns or df["year"].isna().all():
        return
    sub = df.dropna(subset=["year"]).copy()
    sub["year"] = sub["year"].astype(int)
    years = sorted(sub["year"].unique())
    if len(years) < 3:
        return
    stems = set(config.stem_terms)
    fig, ax = plt.subplots(figsize=(11, 5))
    yearly_totals = sub.groupby("year").size()
    for term in config.trend_terms:
        pat = term_pattern(term, term in stems)
        hits = sub.groupby("year")["text_lower"].apply(
            lambda texts: sum(bool(pat.search(t)) for t in texts)
        )
        share = (hits / yearly_totals * 100).reindex(years).fillna(0)
        ax.plot(years, share.values, marker="o", markersize=3, label=term)
    ax.set_xlabel("Publication year")
    ax.set_ylabel("% of papers mentioning term")
    ax.set_title("Concept-term trends in the corpus")
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(outdir / "term_trends.png", dpi=200)
    plt.close(fig)
