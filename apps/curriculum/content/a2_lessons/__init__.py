"""Per-lesson authored A2 data assembled during the rollout.

Each ``lNN.py`` module exports ``DATA`` with the Lektion-N slices that the
aggregator modules (a2_situations, a2_audio, a2_practice, a2_vocab_scenes,
a2_self_study) apply at import time. L1 stays inline in those modules.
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
