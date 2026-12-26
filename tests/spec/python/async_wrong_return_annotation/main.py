# annotating generator functions: the return annotation must admit a generator
from typing import AsyncIterator, Iterator


def gen() -> int:  # ERROR generator cannot return int
    yield 1


async def agen() -> Iterator[int]:  # ERROR async generator needs async iterator
    yield 1


async def ok() -> AsyncIterator[int]:
    yield 1
