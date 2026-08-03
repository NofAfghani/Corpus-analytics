# Example: papers citing Best & Holmes (2010)

This is the worked example bundled with `corpus-analytics`: a systematic-review
corpus of papers that cite Best & Holmes (2010) on the science-for-policy
interface.

- `analysis.yaml` — the config: one concept cluster (A: the science-for-policy
  interface) and the three Best & Holmes "models" (linear / relational /
  systemic) as the classification categories, plus a `vocab_screen` shortlist
  of corpus-derived candidate terms. Fully commented — use it as a template for
  your own corpus.
- `data/scopus_export_Jul 6-2026.csv` — the Scopus export (371 papers after
  dedup). Note it has **no Title column** and ~38 records with no abstract, so
  many papers land as `unclassified`.

Run it:

```bash
corpus-analytics run "examples/best_holmes/data/scopus_export_Jul 6-2026.csv" \
    --config examples/best_holmes/analysis.yaml --outdir analytics_output
```

Expected: 371 papers analysed; categories relational 118 / unclassified 125 /
systemic 68 / linear 34 / mixed 26; 32 papers flagged by the screening rule.

## Deriving the word lists

Cluster A's terms are a *seed* list, not a validated instrument — they name the
science-for-policy interface in the European idiom, whereas this corpus is
health-services heavy and mostly speaks of "knowledge mobilisation" and
"knowledge translation". The `vocab` stage makes that gap visible:

```bash
corpus-analytics vocab "examples/best_holmes/data/scopus_export_Jul 6-2026.csv" \
    --config examples/best_holmes/analysis.yaml --outdir vocab_output
```

Expected: 1954 unique keywords; 110 screened terms across 5 tiers, of which 109
are **not** matched by cluster A. The biggest misses are `policy making` (30
papers), `knowledge mobilisation` (25) and `knowledge translation` (23) — all
absent from the seed list.

## Sample outputs

`output/` holds a committed run of both commands above, so you can see what the
tool produces without running it yourself. Start with `output/summary_report.md`.

| File | From |
|------|------|
| `summary_report.md`, `corpus_enriched.csv`, `topics_top_terms.txt`, `keyword_edges.csv`, `keyword_category_association.csv`, `*.png` | `run` |
| `keyword_frequency.csv` | `vocab` — every corpus keyword by paper count |
| `screened_terms.csv` | `vocab` — the `vocab_screen` shortlist, tiered, with cluster coverage |

