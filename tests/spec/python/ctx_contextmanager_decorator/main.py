# generators and context managers: contextlib decorators carry the yielded type
import contextlib
from typing import Iterator, AsyncIterator


@contextlib.contextmanager
def opened(name: str) -> Iterator[list[str]]:
    yield [name]


@contextlib.asynccontextmanager
async def conn() -> AsyncIterator[int]:
    yield 1


with opened("a") as items:
    items[0].upper()
    items.append(1)  # ERROR int into list of str


async def main() -> None:
    async with conn() as c:
        c.bit_length()
    with conn():  # ERROR async context manager used with with
        pass
