# expressions 6.2.4: an async comprehension needs an async context
async def agen():
    yield 1


async def ok():
    return [x async for x in agen()]


def bad():
    return [x async for x in agen()]  # ERROR! async comprehension outside async function
