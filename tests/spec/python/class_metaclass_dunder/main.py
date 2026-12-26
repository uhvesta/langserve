# datamodel 3.3.11 special method lookup: operators on a class use the metaclass
from typing import Iterator


class Meta(type):
    def __len__(cls) -> int:
        return 2

    def __iter__(cls) -> Iterator[str]:
        yield "a"


class Coll(metaclass=Meta):
    pass


class Plain:
    pass


len(Coll).bit_length()
for item in Coll:
    item.upper()
len(Plain)  # ERROR type has no __len__
