"""End-to-end pipeline orchestration."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless

from .analyze import classify_category, score_clusters
from .config import Config
from .loading import load_corpus
from .network import keyword_category_association, keyword_cooccurrence
from .plots import descriptive_plots, term_trend_plot
from .report import write_report
from .topics import run_topic_model


def run_pipeline(csv_path: Path, config: Config, outdir: Path,
                 n_topics: int = 6, method: str = "lda") -> Path:
    """Run the full analytics pipeline and write outputs to ``outdir``.

    Returns the path to the enriched corpus CSV.
    """
    outdir.mkdir(parents=True, exist_ok=True)

    print(f"Loading {csv_path} ...")
    df = load_corpus(csv_path, config)
    print(f"{len(df)} papers loaded.")

    print("Scoring concept clusters and classifying categories ...")
    df = score_clusters(df, config)
    df = classify_category(df, config)

    print("Generating descriptive plots ...")
    descriptive_plots(df, config, outdir)
    term_trend_plot(df, config, outdir)

    print("Building keyword co-occurrence network ...")
    keyword_cooccurrence(df, outdir)

    print("Associating author keywords with categories ...")
    keyword_category_association(df, config, outdir)

    if len(df) >= 20:
        print(f"Running topic model ({method}, k={n_topics}) ...")
        df = run_topic_model(df, config, outdir, n_topics, method)
    else:
        print("Fewer than 20 papers - skipping topic model (too little text).")

    enriched = outdir / "corpus_enriched.csv"
    df.drop(columns=["text_lower"]).to_csv(enriched, index=False)
    write_report(df, config, csv_path, outdir)
    print(f"\nDone. Results written to {outdir}/")
    return enriched
