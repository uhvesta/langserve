# namedtuples defining: field names may not start with an underscore
from typing import NamedTuple


class Bad(NamedTuple):
    ok: int
    _hidden: int  # ERROR underscore field name
