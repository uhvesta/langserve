# dataclasses inheritance: field order is collected along the MRO
from dataclasses import dataclass, field


@dataclass
class Base:
    a: int
    b: int = 0


@dataclass
class Redeclares(Base):
    a: int = 5


@dataclass
class Child(Base):
    c: str  # ERROR non-default field after inherited default


@dataclass
class KwChild(Base):
    d: str = field(kw_only=True)


Redeclares().a.bit_length()
KwChild(1, d="x").d.upper()
KwChild(1, 2, "x")  # ERROR! d is keyword only
