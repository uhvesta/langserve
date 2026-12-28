"""A star import of a module that makes names may bring any name."""
from _made import *
from _plain import one

print(add(1, 2), sub(1, 2), one())
