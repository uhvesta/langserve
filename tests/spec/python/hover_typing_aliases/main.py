# `typing.List` and its like are the classes they stand for
import typing
from typing import DefaultDict, Dict, List
Names = typing.Dict[str, List[int]]
def f(a: Names, b: List[int], c: DefaultDict[str, int]) -> None:
    for k, v in a.items():
        print(k)
             #^ type: str
        print(v[0])
    d = b[0]
    print(d)
         #^ type: int
    e = c["a"]
    print(e)
         #^ type: int
