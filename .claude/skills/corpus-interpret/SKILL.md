---
name: corpus-interpret
description: Explain the outputs of a corpus-analytics run in plain language. Reads summary_report.md, topics_top_terms.txt, and the enriched/association CSVs from an output directory and walks the user through what the numbers, charts, and labels mean, including data-quality caveats. Triggers on - explain my results, interpret the output, what do these results mean, read the summary report, explain the topics, walk me through analytics_output.
---

# corpus-interpret

Turn a `corpus-analytics` output directory into a plain-language briefing for a
non-technical researcher.

## Steps

1. **Locate the output.** Default `analytics_output/`; ask if unsure. Read
   `summary_report.md` first — it's the human overview and anchors everything.
2. **Read the supporting files** as needed:
   - `topics_top_terms.txt` — the data-driven topics and their top terms.
   - `corpus_enriched.csv` — per-paper scores, `category_label`, `topic`,
     `screening_flag`. Use it to answer specific questions (e.g. show flagged
     papers, or papers in a given category).
   - `keyword_category_association.csv` — distinctive author keywords per
     category (lift). Good for sanity-checking the category labels.
3. **Explain, don't dump.** Cover: how many papers; the category split and what
   each category means *for this corpus*; the screening shortlist; what the
   topics look like and how they relate to the categories; the most-cited papers.
   Name concrete numbers from the files.
4. **Always surface data-quality caveats:**
   - Category labels are keyword heuristics on abstract text — a *first pass* to
     verify manually, not a verdict.
   - A high `unclassified` share usually means missing/thin abstracts or a
     Title-less export, not irrelevance. If asked, compute how many records have
     empty/placeholder ("[No abstract available]") abstracts and flag them as the
     least-reliable rows — these are the papers to pull PDFs for first.
5. Offer next steps: filtering `corpus_enriched.csv` for a subset, refining word
   lists via `corpus-vocab`, or re-running with a different topic count/method.

## Notes

- Interpret the categories using the config's meaning (read `analysis.yaml`),
  not generic definitions.
- Charts (`*.png`) mirror the report: `papers_per_year`, `top_sources`,
  `model_distribution` (category split), `keyword_cooccurrence`, `term_trends`,
  `topics_overview`.
