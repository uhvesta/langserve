# datamodel 3.4 coroutines: __await__, __aenter__ and __aiter__
from typing import Any, Generator


class Ready:
    def __await__(self) -> Generator[Any, None, int]:
        yield
        return 1


class Stream:
    def __aiter__(self) -> "Stream":
        return self

    async def __anext__(self) -> str:
        raise StopAsyncIteration

    async def __aenter__(self) -> Ready:
        return Ready()

    async def __aexit__(self, *a: object) -> None: ...


async def main() -> None:
    (await Ready()).bit_length()
    async with Stream() as r:
        (await r).bit_length()
    async for s in Stream():
        s.upper()
        s.bit_length()  # ERROR str has no bit_length
