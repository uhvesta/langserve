# calls: dict(mapping, **kwargs) preserves dict type instead of collapsing to ?
from typing import Any


def f(preopts: dict[Any, str | None], **options: str) -> None:
    o = dict(preopts, **options)
#   ^ type: variable o: dict[Any, str | None]
    s = o.get("serializer")
#   ^ type: variable s: str | None


def g(preopts: dict[Any, Any | None], **options: Any) -> None:
    o = dict(preopts, **options)
#   ^ type: variable o: dict[Unknown, Unknown]
