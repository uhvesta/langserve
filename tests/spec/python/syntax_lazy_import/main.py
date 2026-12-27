# Python 3.15 imports on first use
import sys
lazy import json
lazy from os import path as p
def f() -> None:
    print(sys, json.dumps(1), p.join("a", "b"))
    json.nothing  # ERROR! no such member
