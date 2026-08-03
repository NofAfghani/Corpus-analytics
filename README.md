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

## Deriving word lists from the corpus (`vocab`)

### The problem it solves

The word lists in your config start as guesses — terms you wrote down from
reading, or borrowed from a paper. Nothing checks them against the corpus. So
you can run the full pipeline, get clean-looking output, and never notice that
your lists miss the vocabulary your field actually uses.

That happened in the bundled example. Its `A_s4p_interface` cluster names the
science-for-policy interface in the European idiom (`science-policy interface`,
`evidence-based policy`) and flags 32 of 371 papers. But the corpus is
health-services heavy and mostly says `knowledge mobilisation` (25 papers),
`knowledge translation` (23) and `policy making` (30) — **none of which the
cluster contains.** The analysis wasn't broken; it was answering a narrower
question than intended, silently.

`vocab` makes that gap visible. Every other stage asks *"how often do my terms
appear in the corpus?"*; `vocab` asks the reverse — *"what does this corpus
actually say, and what are my terms missing?"*

### When to use it

- **Before your first real `run`**, to sanity-check word lists you drafted from
  reading rather than from data.
- **When results look thin** — a screening rule flagging suspiciously few
  papers, or a large `unclassified` share.
- **When your corpus may not share your vocabulary** — a different discipline,
  region, or decade often names the same concept differently.
- **When building a database search string**, where the counts are the evidence
  that a term earns its place.

You do *not* need it for a corpus whose vocabulary you already know well, and it
does nothing for a corpus with no keyword fields (it says so and stops).

### How to use it — four steps

**1. Get the counts.** No config changes needed for this first pass:

```bash
corpus-analytics vocab <scopus_export.csv> --config <analysis.yaml> --outdir vocab_output
```

This writes `vocab_output/keyword_frequency.csv`: every author and index keyword
in your corpus, ranked by how many papers use it. Open it and read the top ~200
rows. Expect roughly three kinds of row — your construct's real vocabulary,
generic noise (`article`, `human`, `female`, country names, method names), and
topic terms specific to your corpus.

**2. Decide what's relevant.** This is a research judgement and the tool will not
make it for you. Pick out the keywords that belong to the concept you're
studying, and group them into tiers that mean something to you. A tiering that
travels well:

| Tier | Meaning | Use in a search string |
|------|---------|------------------------|
| core | directly names your construct | standalone `OR` terms |
| mechanism | the processes/roles that enact it | standalone, with review |
| domain | field-specific analogues of the same idea | include if your scope is that field |
| generic | related but high-noise (`policy`, `knowledge`) | only as `AND`-partners, never alone |

**3. Declare them in the config** under the optional `vocab_screen` section. Tier
names are yours — the code never hardcodes any:

```yaml
vocab_screen:
  core:
    - "knowledge mobilisation"
    - "knowledge mobilization"   # list -is/-iz and hyphen variants separately
    - "knowledge translation"
  generic:
    - "policy"
    - "evidence"
```

**4. Re-run `vocab`.** You now also get `screened_terms.csv`, which joins your
shortlist to its counts and adds the column that matters:

| Column | Meaning |
|--------|---------|
| `tier` | the group you assigned |
| `author_kw_papers` / `index_kw_papers` | papers using the term in each keyword field |
| `max_papers`, `pct_of_corpus` | the larger of the two, as a conservative rank |
| `in_existing_cluster` | **`False` = a gap.** The corpus uses this term; none of your concept clusters match it |

Sort by `in_existing_cluster = False` descending on `max_papers`. Those rows,
top-down, are your candidate additions — each one arriving with the paper count
that justifies it. Add the ones you accept to the relevant `concept_clusters`
entry and re-run `run` to see the effect on `screening_flag`.

### What it will not do

`vocab` **only reports.** It never edits your clusters, and `vocab_screen` is
ignored by `run` — so adding a term to the screen changes no analysis result
until you copy it into a cluster yourself. That separation is deliberate: which
terms belong to your construct is a claim you have to own, and the audit trail
(config in git, counts in CSV) is what makes it defensible to a reviewer.

### Reading the counts correctly

- Frequency is per **paper**, not per mention — a keyword repeated within one
  record counts once.
- **Never sum the author and index columns.** They have different denominators,
  because Scopus indexes only some records. In the bundled example author
  keywords exist for 274/371 papers but index keywords for only 186/371, so an
  index count of 43 is 43-of-186, not 43-of-371. The command prints the
  denominator for each keyword field it finds, so check them before comparing.
- Keywords are normalised (lowercased, whitespace collapsed, light
  de-pluralisation) so variants merge. The de-pluralisation is crude and mangles
  a few display strings — `analysis` becomes `analysi`. The counts are right;
  write terms naturally in `vocab_screen` and they'll be matched anyway.
- `in_existing_cluster` uses the same boundary-aware regexes as the pipeline, so
  a term caught *indirectly* counts as covered: `evidence-informed policy making`
  reports `True` if a cluster contains `evidence-informed policy`.

A worked end-to-end pass, with the numbers it produced, is in
[`examples/best_holmes/README.md`](examples/best_holmes/README.md).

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
| `vocab_screen` | no | Tier name → corpus terms to shortlist in the `vocab` stage (ignored by `run`) |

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
