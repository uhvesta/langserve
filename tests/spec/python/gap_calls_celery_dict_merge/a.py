# gap: celery/app/task.py:728 dict(preopts, **options) with Any yields dict[Unknown, Unknown] (pyright/ty infer dict[str, Any | None])
from typing import Any


def merge(preopts: dict[Any, Any | None], **options: Any) -> dict[Any, Any]:
    merged = dict(preopts, **options)
#   ^ type: variable merged: dict[str, ? | None]
    return merged
