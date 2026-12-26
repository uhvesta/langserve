# expressions 6.4 await: only inside a coroutine function
async def g() -> int:
    return 1


def f() -> None:
    await g()  # ERROR! await outside async function
