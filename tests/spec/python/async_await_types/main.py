# annotating coroutines: calling gives a coroutine, await gives the declared type
import asyncio


async def fetch(n: int) -> str:
    return str(n)


async def main() -> None:
    (await fetch(1)).upper()
    fetch(1).upper()  # ERROR coroutine has no upper
    a, b = await asyncio.gather(fetch(1), fetch(2))
    a.upper()
    b.upper()
    t = asyncio.create_task(fetch(3))
    (await t).upper()
    await 3  # ERROR int is not awaitable
