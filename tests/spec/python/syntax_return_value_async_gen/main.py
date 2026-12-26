# simple_stmts 7.6: an asynchronous generator cannot return a value
async def gen():
    yield 1
    return 2  # ERROR! return with value in async generator
