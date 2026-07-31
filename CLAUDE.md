# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`corpus-analytics` is a configurable bibliometric analytics tool: a Scopus CSV export goes in, and descriptive stats, concept-cluster scores, a rule-based category label per paper, a keyword co-occurrence network, a topic model, trend plots, and a Markdown report come out. **All domain knowledge is external** — the word lists, classification scheme, and screening rule live in a YAML config, not in code. The bundled `examples/best_holmes/` config analyses papers citing Best & Holmes (2010); it is an example, not the core.

Originally a single script (`s4p-corpus-analytics.py`, still present as the pre-refactor reference); the logic now lives in the `corpus_analytics/` package.

## Commands

```bash
# Install (editable) into the existing venv
.venv/Scripts/python -m pip install -e .

# Run via console entry point (after install) ...
corpus-analytics run <csv> --config <analysis.yaml> [--outdir DIR] [--topics N] [--method lda|nmf]
# ... or without installing:
.venv/Scripts/python -m corpus_analytics.cli run <csv> --config <analysis.yaml>

# Bundled example (the behavior-parity baseline: 371 papers)
corpus-analytics run "examples/best_holmes/data/scopus_export_Jul 6-2026.csv" \
    --config examples/best_holmes/analysis.yaml --outdir analytics_output

# Vocabulary discovery: rank the corpus's own keywords, report which ones the
# configured clusters miss. Separate from the pipeline; writes CSVs only.
corpus-analytics vocab <csv> --config <analysis.yaml> [--outdir DIR]
```

No test suite or linter is configured. Deps are pinned in `requirements.txt` and declared loosely in `pyproject.toml`.

## Architecture

The pipeline is a straight line in `corpus_analytics/pipeline.py:run_pipeline`; each stage is its own module and enriches the same pandas DataFrame or writes an output file. The important design fact is the **config seam**:

- **`config.py` is the contract.** `load_config()` parses the YAML into a validated `Config` dataclass. Every downstream stage takes `config` and reads `config.concept_clusters`, `config.categories`, `config.stem_terms`, etc. — nothing domain-specific is hard-coded. Optional sections (`column_aliases`, `extra_stopwords`) fall back to module-level defaults in `config.py`. When adding a knob, add it to `Config` + `load_config` + `validate`, then thread it through the relevant stage.

- **Term matching is boundary-aware, cached, and stem-aware** (`terms.py`). `count_terms()` uses `\b`-anchored regexes so `trust` doesn't fire inside `distrust`. Terms present in `config.stem_terms` get a leading boundary only, so `reflexiv` matches `reflexivity`. The cache key is `(term, is_stem)`.

- **Two independent signals cross-check each other.** `analyze.py:classify_category` labels papers from *abstract* text (dominant category, or `mixed` when the runner-up ≥ `config.mixed_threshold`× the top, or `unclassified`). `network.py:keyword_category_association` then cross-tabs *author keywords* against those labels with a lift metric — deliberately a separate evidence source.

- **Screening is a generic boolean rule** (`analyze.py:score_clusters`): `require_all` clusters must all be present AND at least one `require_any` cluster, producing `screening_flag`. (The Best & Holmes "I1" heuristic is just one instance of this.)

- **Column resolution is alias-based** (`loading.py`). Scopus headers vary; `config.column_aliases` + `find_column()` map them onto canonical keys. The bundled example CSV has **no Title column**, so `load_corpus()` falls back to DOI/row-id and builds `text` from the abstract alone — a big driver of the "unclassified" rate.

- **`vocab.py` runs the arrow backwards.** Every other stage asks "how often do my configured terms appear?"; `vocab` asks "what vocabulary does this corpus use, and what do my terms miss?" It counts author/index keywords by *document frequency*, then flags each `vocab_screen` term with `in_existing_cluster` (computed via the live cluster regexes, so indirect matches count as covered). Relevance judgement stays in YAML — the stage reports, it never edits clusters. Author and index keyword counts have different denominators; never sum them.

- **Guardrails:** topic modelling skips under 20 papers; trend/venue plots skip when the needed columns are absent; matplotlib runs headless (`Agg`, set in `pipeline.py`).

## Conventions / gotchas

- Output columns are domain-neutral: `category_label` (dominant category) and `screening_flag`. (The old script called these `s4p_model_label` and `i1_relevance_flag`.)
- Reserved category names `mixed` and `unclassified` cannot be used as config category keys — `Config.validate()` rejects them.
- Labels are keyword heuristics meant to **support** manual coding; preserve that framing in any report text.
- `examples/best_holmes/analysis.yaml` is the canonical schema example — keep it in sync when the config schema changes.
