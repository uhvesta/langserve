# namedtuples: fields, indexing and unpacking follow the tuple type
from typing import NamedTuple


class Row(NamedTuple):
    ident: int
    label: str = "?"


r = Row(1, "a")
r.ident.bit_length()
r[1].upper()
i, s = Row(2)
s.upper()
i.bit_length()
a, b, c = Row(1)  # ERROR too many names to unpack
r.ident = 3  # ERROR namedtuple is immutable
Row()  # ERROR missing ident
