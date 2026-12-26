# namedtuples defining: defaults must come last
from typing import NamedTuple


class Bad(NamedTuple):
    a: int = 0
    b: str  # ERROR non-default after default
