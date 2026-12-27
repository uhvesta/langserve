# relative import mistakes
from .other import present
from .other import absent  # ERROR! unknown symbol
from .nothing import thing  # ERROR! unresolved module


def fine() -> None:
    present()
