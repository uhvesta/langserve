# datamodel 3.3.1 rich comparison and membership
from typing import Iterator


class V:
    def __lt__(self, o: "V") -> bool:
        return True


class Bag:
    def __contains__(self, x: str) -> bool:
        return True


class It:
    def __iter__(self) -> Iterator[int]:
        yield 1


V() < V()
V() > V()
V() == 1
V() <= V()  # ERROR no __le__
"a" in Bag()
1 in It()
1 in V()  # ERROR not a container
1 < "a"  # ERROR int and str not ordered
