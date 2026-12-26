# dataclasses semantics: a field without default may not follow one with default
from dataclasses import dataclass


@dataclass
class Bad:
    a: int = 0
    b: str  # ERROR non-default field after default
