"""Keyword co-occurrence network and keyword/category association."""

from __future__ import annotations

import re
from collections import Counter
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

from .config import Config


def normalise_keyword(kw: str) -> str:
    kw = kw.strip().lower()
    kw = re.sub(r"\s+", " ", kw)
    # light singularisation for common cases
    if kw.endswith("ies"):
        kw = kw[:-3] + "y"
    elif kw.endswith("s") and not kw.endswith("ss"):
        kw = kw[:-1]
    return kw


def keyword_cooccurrence(df: pd.DataFrame, outdir: Path,
                         top_n: int = 30, min_edge: int = 2) -> None:
    if "author_keywords" not in df.columns:
        print("No author-keywords column - skipping co-occurrence map.")
        return

    kw_lists = (
        df["author_keywords"].fillna("").astype(str)
        .apply(lambda s: [normalise_keyword(k) for k in s.split(";") if k.strip()])
    )
    freq = Counter(k for lst in kw_lists for k in set(lst))
    if not freq:
        print("Author-keywords column is empty - skipping co-occurrence map.")
        return

    top_kws = {k for k, _ in freq.most_common(top_n)}
    edges: Counter = Counter()
    for lst in kw_lists:
        present = sorted(set(lst) & top_kws)
        for a, b in combinations(present, 2):
            edges[(a, b)] += 1

    G = nx.Graph()
    for (a, b), w in edges.items():
        if w >= min_edge:
            G.add_edge(a, b, weight=w)
    for node in list(G.nodes):
        G.nodes[node]["freq"] = freq[node]
    if G.number_of_edges() == 0:
        print("Not enough keyword co-occurrences to draw a network.")
        return

    fig, ax = plt.subplots(figsize=(14, 11))
    pos = nx.spring_layout(G, k=0.6, seed=42, weight="weight")
    sizes = [200 + 90 * G.nodes[n]["freq"] for n in G.nodes]
    widths = [0.5 + 0.6 * G[u][v]["weight"] for u, v in G.edges]
    nx.draw_networkx_edges(G, pos, width=widths, alpha=0.35, ax=ax)
    nx.draw_networkx_nodes(G, pos, node_size=sizes, node_color="#4878a8",
                           alpha=0.85, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=9, ax=ax)
    ax.set_title("Keyword co-occurrence network (author keywords)")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(outdir / "keyword_cooccurrence.png", dpi=200)
    plt.close(fig)

    # also save the edge list for use in VOSviewer / Gephi
    pd.DataFrame(
        [(a, b, w) for (a, b), w in edges.items() if w >= min_edge],
        columns=["keyword_1", "keyword_2", "cooccurrences"],
    ).sort_values("cooccurrences", ascending=False).to_csv(
        outdir / "keyword_edges.csv", index=False
    )


def keyword_category_association(df: pd.DataFrame, config: Config, outdir: Path,
                                 min_papers: int = 3) -> None:
    """Cross-tabulate author keywords against the category labels.

    For each category, reports which author-supplied keywords are most frequent
    and most *distinctive* (lift = within-category rate / corpus base rate).
    This is an independent check on the abstract-based classification, since the
    labels are derived from abstract text, not from author keywords.

    Writes keyword_category_association.csv (one row per keyword x category,
    sorted by category then lift). Keywords appearing in fewer than
    ``min_papers`` within a category are still written but flagged, so
    single-paper high-lift artefacts can be filtered out downstream.
    """
    if "author_keywords" not in df.columns:
        print("No author-keywords column - skipping keyword/category association.")
        return

    kw_lists = df["author_keywords"].fillna("").astype(str).apply(
        lambda s: {normalise_keyword(k) for k in s.split(";") if k.strip()}
    )
    has_kw = kw_lists.map(len) > 0
    n_total = int(has_kw.sum())
    if n_total == 0:
        print("Author-keywords column is empty - skipping keyword/category "
              "association.")
        return

    # corpus-wide document frequency (base rate denominator)
    corpus_df: Counter = Counter()
    for kws in kw_lists[has_kw]:
        corpus_df.update(kws)

    categories = list(config.categories.keys()) + ["mixed", "unclassified"]
    rows = []
    for category in categories:
        sel = has_kw & (df["category_label"] == category)
        n_cat = int(sel.sum())
        if n_cat == 0:
            continue
        cat_df: Counter = Counter()
        for kws in kw_lists[sel]:
            cat_df.update(kws)
        for kw, cnt in cat_df.items():
            within = cnt / n_cat
            base = corpus_df[kw] / n_total
            lift = within / base if base > 0 else float("nan")
            rows.append({
                "category": category,
                "keyword": kw,
                "papers_in_category": cnt,
                "category_papers": n_cat,
                "within_category_rate": round(within, 4),
                "corpus_rate": round(base, 4),
                "lift": round(lift, 2),
                "meets_min_papers": cnt >= min_papers,
            })

    if not rows:
        print("No keyword/category associations to write.")
        return

    result = pd.DataFrame(rows).sort_values(
        ["category", "lift", "papers_in_category"], ascending=[True, False, False]
    )
    result.to_csv(outdir / "keyword_category_association.csv", index=False)
    print(f"Keyword/category association written "
          f"({n_total} papers with author keywords).")
