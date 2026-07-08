# Example: papers citing Best & Holmes (2010)

This is the worked example bundled with `corpus-analytics`. It was the tool's
original use case (S4PXchange Task 2.1): a systematic-review corpus of papers
that cite Best & Holmes (2010) on the science-for-policy interface.

- `analysis.yaml` — the config: four concept clusters (A: S4P interface, B:
  systemic, C: learning/reflexivity, D: enabling conditions) and the three
  Best & Holmes "models" (linear / relational / systemic) as the classification
  categories. Fully commented — use it as a template for your own corpus.
- `data/scopus_export_Jul 6-2026.csv` — the Scopus export (371 papers after
  dedup). Note it has **no Title column** and ~38 records with no abstract, so
  many papers land as `unclassified`.

Run it:

```bash
corpus-analytics run "examples/best_holmes/data/scopus_export_Jul 6-2026.csv" \
    --config examples/best_holmes/analysis.yaml --outdir analytics_output
```

Expected: 371 papers analysed; categories relational 118 / unclassified 125 /
systemic 68 / linear 34 / mixed 26; 11 papers flagged by the screening rule.

## Sample outputs

`output/` holds a committed run of the command above, so you can see what the
tool produces (report, enriched CSV, topics, charts, association tables)
without running it yourself. Start with `output/summary_report.md`.

