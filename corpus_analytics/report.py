"""Human-readable summary report."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import Config


def write_report(df: pd.DataFrame, config: Config, csv_path: Path,
                 outdir: Path) -> None:
    lines = [
        f"# Corpus analytics - {config.name}",
        "",
        f"Input file: `{csv_path}`  |  Papers analysed: **{len(df)}**",
        "",
    ]

    if "screening_flag" in df.columns:
        lines += [
            "## Screening",
            f"- Flagged as likely relevant: "
            f"**{int(df['screening_flag'].sum())}** "
            f"({df['screening_flag'].mean():.0%})",
            "",
        ]

    lines.append("## Category classification (first pass, rule-based)")
    for category, n in df["category_label"].value_counts().items():
        lines.append(f"- {category}: {n} ({n / len(df):.0%})")
    lines += [
        "",
        "> Note: labels are keyword-heuristic only and should be verified",
        "> manually before use.",
        "",
        "## Concept-cluster coverage",
    ]
    for cluster in config.concept_clusters:
        col = f"score_{cluster}"
        covered = (df[col] > 0).mean()
        lines.append(f"- {cluster}: present in {covered:.0%} of papers")

    if "cited_by" in df.columns and df["cited_by"].notna().any():
        lines += ["", "## Most-cited papers in the corpus (snowballing candidates)"]
        top = df.nlargest(10, "cited_by")
        for _, row in top.iterrows():
            year = row["year"] if "year" in df.columns else "n/a"
            lines.append(
                f"- ({int(row['cited_by'])} citations, {year}) {row['title']}"
            )

    lines += [
        "",
        "## Files produced",
        "- corpus_enriched.csv - full corpus with scores, labels, topics",
        "- topics_top_terms.txt - topic model term lists",
        "- keyword_edges.csv - co-occurrence edge list (VOSviewer/Gephi ready)",
        "- keyword_category_association.csv - author keywords per category (with lift)",
        "- PNG charts: papers_per_year, top_sources, model_distribution,",
        "  keyword_cooccurrence, term_trends, topics_overview",
    ]
    (outdir / "summary_report.md").write_text("\n".join(lines), encoding="utf-8")
