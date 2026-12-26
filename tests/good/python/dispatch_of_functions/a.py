from __future__ import annotations

from typing import IO, Any, Callable


class PP:
    _dispatch: dict[
        Callable[..., str],
        Callable[[PP, Any, IO[str], int], None],
    ] = {}

    def _d(self, object: Any, stream: IO[str], indent: int) -> None:
        pass

    _dispatch[dict.__repr__] = _d
