"""Command-line interface: ``corpus-analytics run <csv> --config <yaml>``."""

from __future__ import annotations

import argparse
from pathlib import Path

from .config import load_config
from .loading import load_corpus
from .pipeline import run_pipeline
from .vocab import run_vocab


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="corpus-analytics",
        description="Configurable bibliometric analytics for a Scopus corpus.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="Run the analytics pipeline.")
    run.add_argument("csv", type=Path, help="Scopus CSV export")
    run.add_argument("--config", "-c", type=Path, required=True,
                     help="YAML analysis config (concept clusters, categories, ...)")
    run.add_argument("--outdir", type=Path, default=Path("analytics_output"))
    run.add_argument("--topics", type=int, default=6,
                     help="Number of topics for the topic model (default 6)")
    run.add_argument("--method", choices=["lda", "nmf"], default="lda",
                     help="Topic modelling method (default lda)")

    vocab = sub.add_parser(
        "vocab",
        help="Derive candidate terms from the corpus keywords (no analytics).",
        description="Rank the corpus's own author/index keywords by how many "
                    "papers use them, and report which of the terms named in "
                    "the config's 'vocab_screen' section the existing concept "
                    "clusters already match. Use it to build defensible word "
                    "lists before editing the clusters.",
    )
    vocab.add_argument("csv", type=Path, help="Scopus CSV export")
    vocab.add_argument("--config", "-c", type=Path, required=True,
                       help="YAML analysis config")
    vocab.add_argument("--outdir", type=Path, default=Path("vocab_output"))
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    config = load_config(args.config)
    if args.command == "run":
        run_pipeline(args.csv, config, args.outdir,
                     n_topics=args.topics, method=args.method)
    elif args.command == "vocab":
        run_vocab(load_corpus(args.csv, config), config, args.outdir)


if __name__ == "__main__":
    main()
