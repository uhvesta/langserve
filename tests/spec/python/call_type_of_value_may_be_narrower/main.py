"""`type(x)` is the class that `x` has when it runs, not the one we know of it."""
import sys
from collections import deque

it = iter(deque([1, 2]))
print(next(type(it)(deque([1, 2]))))  # ERROR~ as `Iterator` it takes nothing

Module = type(sys)


class Quiet(Module):
    def __delattr__(self, name):
        Module.__delattr__(self, name)  # ERROR~ one argument on `type`


q = Quiet("q")
q.a = 1
del q.a


class Point:
    def __init__(self, x):
        self.x = x


class Origin(Point):
    def __init__(self):
        super().__init__(0)


def fresh(p: Point):
    return type(p)()  # ERROR~ `Point` needs x


print(fresh(Origin()).x)


def later():
    Point()  # ERROR!
    Origin(1)  # ERROR!
