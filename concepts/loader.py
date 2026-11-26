"""Discovers available concepts by folder name so run_pipeline.py can do
`--concept lesson_explainer` without a central registry to maintain by hand.
"""

import importlib
from pathlib import Path

CONCEPTS_DIR = Path(__file__).parent


def available_concepts() -> list[str]:
    return sorted(
        p.name for p in CONCEPTS_DIR.iterdir()
        if p.is_dir() and (p / "concept.py").exists()
    )


def load_concept_module(name: str):
    if name not in available_concepts():
        raise ValueError(f"Unknown concept '{name}'. Available: {available_concepts()}")
    return importlib.import_module(f"concepts.{name}.concept")
