"""Versioned payload helper for authored checkpoint/probe metadata.

Checkpoint metadata lives in the activity's server-side payload snapshot (it is
never sent to the client and never changed after the attempt). This module
provides the additive, versioned shape used by the pilot activity builder.
"""
from __future__ import annotations

from .course_progress import POLICY_VERSION

CHECKPOINT_PAYLOAD_KEY = "checkpoint_meta"


def checkpoint_meta(*, objective, purpose="checkpoint", checkpoint="", context="",
                    family="", transfer=False, unseen=True, size=4,
                    policy_version=POLICY_VERSION, skill="", task_id=""):
    return {
        CHECKPOINT_PAYLOAD_KEY: {
            "schema_version": 1,
            "objective": objective,
            "purpose": purpose,
            "checkpoint": checkpoint,
            "context": context,
            "family": family,
            "transfer": bool(transfer),
            "unseen": bool(unseen),
            "size": int(size),
            "policy_version": policy_version,
            "skill": skill,
            "task_id": task_id,
        }
    }


def pilot_meta(task, *, checkpoint_id, size=4):
    return checkpoint_meta(
        objective=task["objective"],
        purpose=task.get("purpose", "checkpoint"),
        checkpoint=checkpoint_id,
        context=task.get("context", ""),
        family=task.get("family", ""),
        transfer=bool(task.get("transfer")),
        unseen=bool(task.get("unseen", True)),
        size=size,
        skill=task.get("skill", "reading"),
        task_id=task.get("id", ""),
    )
