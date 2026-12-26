import sys

if sys.platform == "win32":
    class Pipe:
        pass


def make(kind: str) -> object:
    if kind == "pipe":
        return Pipe()
    return None
