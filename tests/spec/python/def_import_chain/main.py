# import.rst: names followed through a package and an alias
import pkg
from pkg import helper as h


def f() -> None:
    h()
   #^ def: pkg/deep.py:2
    pkg.deep.CONST.bit_length()
            #^ def: pkg/deep.py:8
