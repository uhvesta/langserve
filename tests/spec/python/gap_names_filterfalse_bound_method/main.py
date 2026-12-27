# gap (more-itertools): filterfalse(seen.__contains__, iterable) yields element type Unknown
from collections.abc import Iterable, Iterator
from itertools import filterfalse

def unique_everseen(iterable: Iterable[object]) -> Iterator[object]:
    seen = set()
    for element in filterfalse(seen.__contains__, iterable):
        seen.add(element)
        yield element
