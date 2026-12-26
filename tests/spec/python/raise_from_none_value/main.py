def f(e: BaseException | None):
    if e is None:
        raise ValueError from e
    raise ValueError from e
def g(e: int):
    raise ValueError from e  # ERROR
