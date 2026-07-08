"""Topic modelling (LDA or NMF)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.decomposition import NMF, LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from .config import Config


def run_topic_model(df: pd.DataFrame, config: Config, outdir: Path,
                    n_topics: int, method: str) -> pd.DataFrame:
    stop = list(
        CountVectorizer(stop_words="english").get_stop_words()
        | set(config.extra_stopwords)
    )
    if method == "nmf":
        vec = TfidfVectorizer(stop_words=stop, ngram_range=(1, 2),
                              max_df=0.9, min_df=3, max_features=4000)
        X = vec.fit_transform(df["text"])
        model = NMF(n_components=n_topics, random_state=42, max_iter=400)
    else:
        vec = CountVectorizer(stop_words=stop, ngram_range=(1, 2),
                              max_df=0.9, min_df=3, max_features=4000)
        X = vec.fit_transform(df["text"])
        model = LatentDirichletAllocation(
            n_components=n_topics, random_state=42, learning_method="batch"
        )
    doc_topic = model.fit_transform(X)
    terms = np.array(vec.get_feature_names_out())

    topic_summaries = []
    for i, comp in enumerate(model.components_):
        top_terms = terms[np.argsort(comp)[::-1][:12]]
        topic_summaries.append((i, ", ".join(top_terms)))

    df["topic"] = doc_topic.argmax(axis=1)
    df["topic_confidence"] = doc_topic.max(axis=1).round(3)

    # plot topic sizes with top terms as labels
    import matplotlib.pyplot as plt
    counts = df["topic"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(11, 0.65 * n_topics + 2))
    labels = [
        f"T{i}: {summary.split(',')[0]}, {summary.split(',')[1]},"
        f"{summary.split(',')[2]}"
        for i, summary in topic_summaries
    ]
    ax.barh(labels, [counts.get(i, 0) for i, _ in topic_summaries],
            color="#4878a8")
    ax.set_xlabel("Number of papers (dominant topic)")
    ax.set_title(f"Topic model overview ({method.upper()}, k={n_topics})")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(outdir / "topics_overview.png", dpi=200)
    plt.close(fig)

    with open(outdir / "topics_top_terms.txt", "w", encoding="utf-8") as fh:
        for i, summary in topic_summaries:
            fh.write(f"Topic {i} ({counts.get(i, 0)} papers): {summary}\n")

    return df
