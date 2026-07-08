"""Command-line interface: ``corpus-analytics run <csv> --config <yaml>``."""

from __future__ import annotations

import argparse
from pathlib import Path

from .config import load_config
from .pipeline import run_pipeline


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
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    if args.command == "run":
        config = load_config(args.config)
        run_pipeline(args.csv, config, args.outdir,
                     n_topics=args.topics, method=args.method)


if __name__ == "__main__":
    main()
