# async for: union of async iterators yields the union of element types
from typing import AsyncIterator


async def f(it: AsyncIterator[int] | AsyncIterator[str]) -> None:
    async for x in it:
        a = x
#       ^ type: variable a: int | str


async def g(it: AsyncIterator[int] | None) -> None:
    async for x in it:  # ERROR async
        pass
