"""Everything a star brings here is written down."""
from _listed import *
from _plain import *

print(one(), two())


def later():
    return missing()  # ERROR!


def never():
    return three()  # ERROR!
