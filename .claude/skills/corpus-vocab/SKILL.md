---
name: corpus-vocab
description: Build or refine the word lists for a corpus-analytics analysis.yaml. Guides the user to define concept clusters, classification categories, trend terms, stem terms, and the screening rule, explaining whole-word vs stem matching and the mixed threshold. Triggers on - build my word lists, define concept clusters, define categories, edit analysis.yaml, help me pick search terms, refine my corpus config, screening rule.
---

# corpus-vocab

Help the user turn their research framework into a valid `analysis.yaml` for
`corpus-analytics`. Output: a written/edited config that `load_config` accepts.

## How the vocabulary drives the tool (explain as needed)

- **`concept_clusters`** — named thematic term groups. Each is scored per paper
  (count of matching terms) and can feed the screening rule. Use these for the
  themes you want to *measure coverage of*.
- **`categories`** — a classification scheme. Each paper is labelled by its
  dominant category; `mixed` if the runner-up ≥ `mixed_threshold`× the top;
  `unclassified` if nothing matches. Use these for a *scheme you sort papers into*
  (e.g. competing models/approaches). Note `mixed` and `unclassified` are
  reserved and can't be category names.
- **Matching is whole-word and case-insensitive**: `trust` won't match inside
  `distrust`. For prefixes you want across inflections (e.g. `reflexiv` →
  `reflexivity`, `reflexive`), add them to **`stem_terms`**.
- **`trend_terms`** — terms plotted as % of papers per year.
- **`screening`** — `require_all` clusters must all be present AND at least one
  `require_any` cluster, producing a `screening_flag` (a relevance shortlist).

## Steps

1. Read the user's current `analysis.yaml` (or start from
   `examples/best_holmes/analysis.yaml`). Confirm the `name`.
2. For each cluster/category, elicit the concept, then propose a term list —
   include common spelling variants (UK/US: organis/organiz), hyphenation
   variants (`co-production`/`coproduction`), acronyms, and singular/plural where
   the whole-word rule matters. Confirm with the user; don't over-generate.
3. Ask which terms are prefixes → `stem_terms`. Watch for terms that would
   over-match as stems.
4. Set the `screening` rule from the user's inclusion criteria; keep it simple.
5. Pick `trend_terms` (the handful worth tracking over time) and, if needed,
   `mixed_threshold` (default 0.6).
6. Write the file. Then validate by loading it:
   `.venv/Scripts/python -c "from corpus_analytics.config import load_config; load_config('PATH')"`
   Fix any `ValueError` it raises (unknown screening cluster, reserved category
   name, etc.).

## Notes

- Prefer precision over recall in category terms — spurious hits create noisy
  labels. Remind the user labels are a first pass to be verified manually.
- After a run, `corpus-vocab` pairs well with iterating on terms using the
  `keyword_category_association.csv` output (shows distinctive keywords per
  category) to spot missing or mis-assigned terms.
