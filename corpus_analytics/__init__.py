"""corpus_analytics — configurable bibliometric analytics for a citing corpus.

Point the tool at a Scopus CSV export and a YAML analysis config; it produces
descriptive stats, concept-cluster scores, a rule-based category label per
paper, a keyword co-occurrence network, a topic model, trend plots and a
human-readable report.
"""

from __future__ import annotations

from .config import Config, load_config
from .pipeline import run_pipeline

__version__ = "0.1.0"

__all__ = ["Config", "load_config", "run_pipeline", "__version__"]
