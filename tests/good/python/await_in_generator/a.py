async def twice(n: int) -> int:
    return n * 2


def make(n: int):
    return (i for i in range(n) if await twice(i))


async def rows(xs):
    gen = ([i + j async for i in xs] for j in [1, 2])
    return [x async for x in gen]
