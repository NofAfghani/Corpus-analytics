"""Loading and normalising a Scopus CSV export."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

from .config import Config


def find_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    lower_map = {c.lower().strip(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    return None


def load_corpus(path: Path, config: Config) -> pd.DataFrame:
    """Load a Scopus CSV export and normalise column names.

    Uses ``config.column_aliases`` to map the export's varying headers onto
    canonical keys (title, abstract, year, ...). Builds a ``text`` column
    (title + abstract, falling back to keywords or title alone) and a
    ``text_lower`` helper used by the term scorers.
    """
    # Scopus exports are UTF-8 with BOM more often than not
    for enc in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            df = pd.read_csv(path, encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise SystemExit(f"Could not decode {path} with common encodings.")

    resolved = {}
    for key, aliases in config.column_aliases.items():
        col = find_column(df, aliases)
        if col is not None:
            resolved[key] = col

    out = pd.DataFrame()
    title_is_real = "title" in resolved
    if title_is_real:
        out["title"] = df[resolved["title"]].fillna("").astype(str)
    else:
        print("WARNING: no title column found - falling back to DOI/row id "
              "as identifier.", file=sys.stderr)
        doi_col = resolved.get("doi")
        out["title"] = (
            df[doi_col].fillna("").astype(str) if doi_col
            else pd.Series([f"record_{i}" for i in range(len(df))])
        )
    out["abstract"] = (
        df[resolved["abstract"]].fillna("").astype(str)
        if "abstract" in resolved else ""
    )
    if "abstract" not in resolved:
        # Fall back to keyword fields as the text basis
        kw_parts = []
        for key in ("author_keywords", "index_keywords"):
            if key in resolved:
                kw_parts.append(
                    df[resolved[key]].fillna("").astype(str)
                    .str.replace(";", ". ")
                )
        if kw_parts:
            fallback = kw_parts[0]
            for part in kw_parts[1:]:
                fallback = fallback + ". " + part
            out["abstract"] = fallback
            print("WARNING: no abstract column - using author + index "
                  "keywords as text basis. Term scores and topic labels "
                  "will be coarser; re-export from Scopus with 'Abstract & "
                  "keywords' ticked for full analysis.", file=sys.stderr)
        else:
            print("WARNING: no abstract or keyword columns - text analytics "
                  "will run on titles only.", file=sys.stderr)
    for key in ("year", "source", "authors", "cited_by",
                "author_keywords", "index_keywords", "doi"):
        if key in resolved:
            out[key] = df[resolved[key]]

    if "year" in out.columns:
        out["year"] = pd.to_numeric(out["year"], errors="coerce").astype("Int64")
    if "cited_by" in out.columns:
        out["cited_by"] = pd.to_numeric(out["cited_by"], errors="coerce")

    # Scopus abstracts frequently end with a copyright line - strip it
    out["abstract"] = out["abstract"].str.replace(
        r"(©|\(c\)|Copyright).{0,200}$", "", regex=True, flags=re.IGNORECASE
    )
    if title_is_real:
        out["text"] = (out["title"] + ". " + out["abstract"]).str.strip()
    else:
        out["text"] = out["abstract"].str.strip()
    out["text_lower"] = out["text"].str.lower()

    # Drop rows with essentially no text and exact duplicates
    before = len(out)
    out = out[out["text"].str.len() > 20].copy()
    # Deduplicate on title, but never collapse rows whose identifier is empty
    dup_mask = out["title"].str.strip().ne("") & out.duplicated(subset="title")
    out = out[~dup_mask].reset_index(drop=True)
    if len(out) < before:
        print(f"Dropped {before - len(out)} empty/duplicate rows.")

    return out
