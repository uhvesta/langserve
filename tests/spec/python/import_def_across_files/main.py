# import.rst / name binding: definitions found through re-exports
from pkg import Widget, build


def use() -> int:
    w = build()
       #^ def: pkg/impl.py:14
    return w.size()
            #^ def: pkg/impl.py:8
