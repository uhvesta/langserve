# __iter__ of the class itself decides what a loop over it gives, not a later base
from collections.abc import Iterator, MutableMapping


class Item:
    name = "n"


class Jar:
    def __iter__(self) -> Iterator[Item]:
        return iter([Item()])


class Both(Jar, MutableMapping[str, str]):  # type: ignore
    def __iter__(self) -> Iterator[Item]:  # type: ignore
        return super().__iter__()


def names(b: Both) -> list[str]:
    for item in b:
        item
    #    ^ type: Item
    return [i.name for i in b]
