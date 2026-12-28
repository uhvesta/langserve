"""Fills itself with names, and `__all__` too."""

__all__ = []

for _name in ["add", "sub"]:
    vars()[_name] = lambda a, b: (a, b)
    __all__.append(_name)
