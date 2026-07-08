# corpus-analytics

[![CI](https://github.com/NofAfghani/Corpus-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/NofAfghani/Corpus-analytics/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/downloads/)

Configurable bibliometric analytics for a **citing corpus**. Point it at a
Scopus CSV export and a YAML config describing your themes, and it produces
descriptive statistics, concept-cluster scores, a rule-based category label per
paper, a keyword co-occurrence network, a topic model, trend plots, and a
plain-language report.

All the domain-specific knowledge — the word lists, the classification scheme,
the screening rule — lives in an editable YAML file, so the same tool works for
any literature. The bundled example (`examples/best_holmes/`) analyses papers
citing Best & Holmes (2010) on science-for-policy; copy it as a starting point.

> **New to this / not using Claude Code?** See
> [`docs/GUIDE.md`](docs/GUIDE.md) for a detailed step-by-step walkthrough —
> installing Python, exporting from Scopus, where to store your corpus, writing
> the config section by section, running, and reading the outputs.

## Install

```bash
python -m venv .venv
.venv/Scripts/activate      # Windows;  source .venv/bin/activate on macOS/Linux
pip install -e .
```

## Run

```bash
corpus-analytics run <scopus_export.csv> --config <analysis.yaml> [--outdir DIR] [--topics N] [--method lda|nmf]
```

Try the bundled example:

```bash
corpus-analytics run "examples/best_holmes/data/scopus_export_Jul 6-2026.csv" \
    --config examples/best_holmes/analysis.yaml --outdir analytics_output
```

Outputs land in `--outdir` (default `analytics_output/`):

| File | What it is |
|------|------------|
| `summary_report.md` | Plain-language overview — start here |
| `corpus_enriched.csv` | Every paper + its cluster scores, category label, topic |
| `topics_top_terms.txt` | Data-driven topics and their top terms |
| `keyword_edges.csv` | Co-occurrence edge list (VOSviewer/Gephi ready) |
| `keyword_category_association.csv` | Which author keywords go with which category (with lift) |
| `*.png` | Charts: papers/year, top venues, category split, keyword network, term trends, topics |

## Writing your own config

See `examples/best_holmes/analysis.yaml` for a fully commented example. The
schema:

| Key | Required | Meaning |
|-----|----------|---------|
| `name` | no | Title used in the report and plots |
| `concept_clusters` | **yes** | Named thematic term groups, scored per paper |
| `categories` | **yes** | Classification scheme; each paper gets its dominant category (or `mixed`/`unclassified`) |
| `mixed_threshold` | no (0.6) | Runner-up ≥ this fraction of the top → labelled `mixed` |
| `stem_terms` | no | Terms that match word-initially (e.g. `reflexiv` → `reflexivity`) |
| `trend_terms` | no | Terms tracked over time in the trend plot |
| `screening` | no | `require_all` / `require_any` clusters → a `screening_flag` column |
| `extra_stopwords` | no | Added to the topic model's English stopword list (a sensible default is built in) |
| `column_aliases` | no | Header names to map onto canonical fields (Scopus defaults built in) |

Term matching is **whole-word and case-insensitive**: `trust` will not match
inside `distrust`. Use `stem_terms` for prefixes you want to catch across
inflections.

## Notes

- Runs headless (matplotlib `Agg`); no display needed.
- The topic model is skipped for corpora under 20 papers.
- Category labels are keyword heuristics meant to **support** manual coding, not
  replace it — verify before reporting.

## Skills

Three Claude Code skills under `.claude/skills/` help you use the tool: set up a
new analysis (`corpus-setup`), build your word lists (`corpus-vocab`), and
interpret the results (`corpus-interpret`).
