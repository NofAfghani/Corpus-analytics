# Step-by-step guide: running your own analysis

This guide is for people who want to analyse a literature corpus with
`corpus-analytics` **without Claude Code** — just a terminal and a text editor.
It walks the whole way through: installing the tool, exporting your corpus from
Scopus, setting up your folder, writing the config, running the analysis, and
reading the results.

If you just want to try the bundled example first, jump to
[Step 6](#step-6-run-the-analysis) and use the `examples/best_holmes/` paths.

---

## What you need

- **Python 3.11 or newer.** Check with `python --version`. If you don't have it,
  install from [python.org](https://www.python.org/downloads/) (on Windows, tick
  *"Add Python to PATH"* in the installer).
- A **text editor** for the config file. Notepad works; VS Code, Notepad++, or
  any editor that shows plain text is better because YAML is whitespace-sensitive.
- A **Scopus subscription** (usually via your university) to export the corpus.
  Any tool that can produce the same CSV columns works too — Scopus is just the
  tested default.

---

## Step 1 — Get the code

Download or clone this repository to a folder you control, e.g.
`C:\Users\you\Projects\Corpus-analytics`. Either:

- **Clone with git:** `git clone <repo-url>` then `cd Corpus-analytics`, or
- **Download the ZIP** from the repository page and unzip it.

Open a terminal (PowerShell on Windows, Terminal on macOS/Linux) and move into
that folder. Every command below assumes you are **inside the project folder**:

```powershell
cd C:\Users\you\Projects\Corpus-analytics
```

## Step 2 — Create a virtual environment and install

A virtual environment keeps this tool's dependencies separate from the rest of
your system. You only do this once.

```powershell
python -m venv .venv
```

Activate it:

- **Windows (PowerShell):** `.venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source .venv/bin/activate`

> If PowerShell blocks activation with an *execution policy* error, run
> `Set-ExecutionPolicy -Scope Process -Bypass` once in that window, or skip
> activation and prefix every command with `.venv\Scripts\python -m` instead of
> `python -m`.

Then install the tool (editable install, so it picks up any edits):

```powershell
pip install -e .
```

Confirm it worked:

```powershell
corpus-analytics --help
```

You should see the usage text. If you get *"command not found"*, the venv isn't
active — use `.venv\Scripts\python -m corpus_analytics.cli --help` instead.

## Step 3 — Export your corpus from Scopus

1. Run your search in [Scopus](https://www.scopus.com) and refine it until the
   result set is the corpus you want to analyse.
2. Select all results and choose **Export → CSV**.
3. In the field picker, make sure you include at least: **Title** (if available),
   **Authors**, **Year**, **Source title** (venue), **Abstract**, **Author
   Keywords**, **DOI**. More columns are harmless; the tool only reads what it
   recognises.
4. Save the downloaded `.csv` file.

> The bundled example export happens to have **no Title column**, which is why
> many of its papers end up `unclassified`. Include Title if you can — it gives
> the classifier more text to work with.

## Step 4 — Set up your working folder

You don't have to keep your data inside this repo, but the simplest layout is to
copy the example folder and edit it. From the project root:

```powershell
# make a folder for your project (any name)
mkdir my_analysis
mkdir my_analysis\data
```

Then:

- **Put your corpus CSV** in `my_analysis\data\` — e.g.
  `my_analysis\data\my_corpus.csv`.
- **Copy the example config** to edit as your starting point:

  ```powershell
  copy examples\best_holmes\analysis.yaml my_analysis\analysis.yaml
  ```

Your folder now looks like:

```
my_analysis/
├── analysis.yaml          <- the config you'll edit (Step 5)
└── data/
    └── my_corpus.csv      <- your Scopus export
```

## Step 5 — Define your keywords (edit `analysis.yaml`)

Open `my_analysis\analysis.yaml` in your text editor. This file is **all the
domain knowledge** — the tool has no built-in topic vocabulary. Edit these
sections to match your own research question. (The example is fully commented;
keep the structure and indentation, just change the words.)

**A word on matching:** terms are matched **whole-word and case-insensitive**, so
`trust` will *not* fire inside `distrust`. If you want a prefix to catch all its
inflections (e.g. `reflexiv` → `reflexivity`, `reflexive`), list it under
`stem_terms`.

| Section | Required? | What to put there |
|---------|-----------|-------------------|
| `name` | optional | A title for your analysis; shown in the report and plots. |
| `concept_clusters` | **yes** | Your main themes. Each is a named group of terms; every paper gets a score per cluster. Use 2–6 clusters with a handful of terms each. |
| `categories` | **yes** | Your classification scheme. Each paper is labelled with its **dominant** category (or `mixed`/`unclassified`). Don't use the reserved names `mixed` or `unclassified` as your own category keys. |
| `mixed_threshold` | optional (0.6) | If the runner-up category scores ≥ this fraction of the top one, the paper is labelled `mixed`. Lower it to get more `mixed` labels. |
| `stem_terms` | optional | Prefixes that should match word-initially across inflections. |
| `trend_terms` | optional | Terms to track over time in the trend plot. |
| `screening` | optional | A boolean rule: `require_all` clusters must **all** appear, **and** at least one `require_any` cluster, to set a `screening_flag`. Use it to shortlist papers. |
| `extra_stopwords` | optional | Extra words to drop from the topic model (journal names, boilerplate). A sensible default list is built in. |
| `column_aliases` | optional | Only needed if your CSV's column headers differ from Scopus defaults. Maps your header names onto the fields the tool expects. |

Practical tips:

- **Start small.** Get 2–3 clusters and 2–3 categories working, run it, then
  refine the word lists based on what you see in `corpus_enriched.csv`.
- **Watch your indentation.** YAML uses spaces, not tabs. Each list item is a
  `- "term"` line indented under its group.
- Quote every term (`- "science for policy"`), especially multi-word ones.

## Step 6 — Run the analysis

With the venv active and from the project root:

```powershell
corpus-analytics run "my_analysis\data\my_corpus.csv" --config "my_analysis\analysis.yaml" --outdir my_analysis\output
```

If the venv isn't active, use the no-install form instead:

```powershell
.venv\Scripts\python -m corpus_analytics.cli run "my_analysis\data\my_corpus.csv" --config "my_analysis\analysis.yaml" --outdir my_analysis\output
```

Optional flags:

- `--topics N` — number of topics for the topic model (default 6).
- `--method lda|nmf` — topic modelling method (default `lda`).

> **Keep the quotes** around any path that contains a space.

You'll see progress lines ending in `Done. Results written to my_analysis/output/`.

## Step 7 — Read the results

Everything lands in your `--outdir`. Open them in this order:

| File | What it is |
|------|------------|
| `summary_report.md` | **Start here.** Plain-language overview of the whole run. |
| `corpus_enriched.csv` | Every paper with its cluster scores, category label, and topic — open in Excel to spot-check the labels. |
| `topics_top_terms.txt` | The data-driven topics and their top terms. |
| `keyword_category_association.csv` | Which author keywords go with which category (with a lift metric). |
| `keyword_edges.csv` | Keyword co-occurrence edges — importable into VOSviewer or Gephi. |
| `*.png` | Charts: papers per year, top venues, category split, keyword network, term trends, topics. |

**Important:** the category labels are keyword heuristics meant to **support**
manual coding, not replace it. Always verify a sample against the abstracts
before reporting numbers.

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `command not found: corpus-analytics` | The venv isn't active, or install didn't run. Activate it (Step 2) or use `.venv\Scripts\python -m corpus_analytics.cli ...`. |
| `No module named 'corpus_analytics'` | Run `pip install -e .` from the project root with the venv active. |
| `FileNotFoundError` on the CSV or config | Check the paths; run from the project root; keep quotes around paths with spaces. |
| Almost everything is `unclassified` | Your CSV may lack a Title/abstract, or your `categories` terms don't match the text. Open `corpus_enriched.csv` and widen your term lists. |
| "topic model skipped" | The topic model needs at least 20 papers. |
| A YAML error on startup | Usually a tab instead of spaces, or a missing quote. Check the indentation of the section named in the error. |

## Getting help refining the config

If you *do* have Claude Code, three skills automate the fiddly parts:
`corpus-setup` (scaffold a new project), `corpus-vocab` (build the word lists),
and `corpus-interpret` (explain the outputs). Without Claude Code, the commented
`examples/best_holmes/analysis.yaml` is the reference schema — copy and adapt it.
