# annotating generator functions: async generators need async for
from typing import AsyncIterator


async def count() -> AsyncIterator[int]:
    yield 1


async def main() -> None:
    async for n in count():
        n.bit_length()
    vals = [n async for n in count()]
    vals.append(2)
    for n in count():  # ERROR not iterable synchronously
        pass
    await count()  # ERROR async generator is not awaitable
