# narrowing: isinstance(cls, Exception) on type[Exception] narrows to Exception
def f(exc_class: type[Exception]) -> None:
    if isinstance(exc_class, Exception):
        e = exc_class
#       ^ type: variable e: Exception
