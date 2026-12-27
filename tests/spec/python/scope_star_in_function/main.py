# simple_stmts 7.11 import: the wildcard form is only allowed at module level
def f() -> None:
    from os import *  # ERROR! import star only at module level
