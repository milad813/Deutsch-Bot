"""Per-lesson authored B1 data assembled during the rollout.

Each ``lNN.py`` module exports ``DATA`` with the Lektion-N slices that the
aggregator modules (b1_situations, b1_audio, b1_practice, b1_vocab_scenes,
b1_self_study) apply at import time.
"""
import importlib
from pathlib import Path


def collected() -> dict:
    result = {}
    for path in sorted(Path(__file__).parent.glob("l*.py")):
        module = importlib.import_module(f"{__name__}.{path.stem}")
        data = getattr(module, "DATA", None)
        if data and isinstance(data, dict) and data.get("number"):
            result[data["number"]] = data
    return result
