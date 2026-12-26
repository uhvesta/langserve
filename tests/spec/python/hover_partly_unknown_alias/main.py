# an alias has its name also where a part of it is unknown
from collections.abc import Mapping
from nowhere import D
Loose = Mapping[str, str] | D[str]
def f(a: Loose | None) -> None:
    print(a)
         #^ type: Loose | None
    if a is not None:
        print(a)
             #^ type: Loose
