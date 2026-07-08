---
name: corpus-setup
description: Set up a new corpus-analytics project. Interviews the user about their research question and corpus, then scaffolds a working folder with a Scopus CSV and a starter analysis.yaml config. Triggers on - set up a new corpus analysis, start a bibliometric analysis, new corpus-analytics project, analyse a new corpus, set up a literature analysis.
---

# corpus-setup

Bootstrap a new analysis for the `corpus-analytics` tool. Goal: leave the user
with a folder containing their data and a valid `analysis.yaml` they can run,
then hand off to `corpus-vocab` to flesh out the word lists.

## Steps

1. **Understand the corpus and question.** Ask, briefly:
   - What is the research question / what corpus is this? (one line — becomes `name`)
   - Where is the Scopus CSV export? (path) If they don't have one yet, tell them
     to export from Scopus with **"Abstract & keywords"** ticked — abstracts drive
     everything; title-only exports give coarse results.
   - Do they already have themes/categories in mind, or should we derive them?

2. **Inspect the CSV.** Read the header row and a couple of rows. Confirm which
   canonical fields are present (title, abstract, year, source, cited by, author
   keywords, DOI). Flag missing Title or Abstract columns explicitly — they
   change what the tool can do (see the loading fallback in `corpus_analytics/loading.py`).

3. **Scaffold the folder.** Create `analyses/<slug>/` (or a location the user
   picks) with a `data/` subfolder; copy or point at the CSV. Copy
   `examples/best_holmes/analysis.yaml` to `analyses/<slug>/analysis.yaml` as a
   starting template and set `name`.

4. **Decide word lists now or next.** If the user has clear themes, offer to run
   `corpus-vocab` to build `concept_clusters`, `categories`, `trend_terms`, and
   the `screening` rule interactively. If not, leave the Best & Holmes lists as a
   placeholder and clearly tell them they MUST edit them for their own corpus.

5. **Show the run command** and offer to run it:
   `corpus-analytics run <csv> --config analyses/<slug>/analysis.yaml --outdir analyses/<slug>/output`

## Notes

- Do not invent themes the user didn't ask for; when deriving, propose and confirm.
- Keep the interview short — 3-4 questions, not a questionnaire.
- The config schema and every option are documented in the project `README.md`
  and `examples/best_holmes/analysis.yaml`; read those rather than guessing keys.
