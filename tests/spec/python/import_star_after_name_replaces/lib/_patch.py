from typing import List

from ._client import Client as Generated


class Client(Generated):
    def complete(self) -> str:
        return "done"


class Other:
    """Not listed, so not taken."""
    a = 1


class Last:
    """Replaced again by what comes later."""
    a = 1


__all__: List[str] = ["Client", "Last"]
