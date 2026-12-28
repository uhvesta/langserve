# a decorator that declares nothing and returns a lambda keeps the decorated function
from lib import mark


@mark(patchable=True)
def dump() -> str:
    return ""


log = dump()
#^ type: str
