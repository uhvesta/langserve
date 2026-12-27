# PEP 810: lazy imports are banned in functions, classes, try blocks, star imports, and __future__
lazy from __future__ import annotations  # ERROR!
lazy from os import *  # ERROR!

if True:
    lazy import json

def f() -> None:
    lazy import os  # ERROR!

class C:
    lazy import sys  # ERROR!

try:
    lazy import math  # ERROR!
except ImportError:
    pass
