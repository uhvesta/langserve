"""A loop that takes elements apart fails only where the elements are surely no sequences."""
from itertools import product

cases: tuple[tuple[tuple[int], int, float]] = (  # ERROR~ declared as something else
    ((1, 2), 3, {"eps": 1}),
    ((4,), 5, {}),
)
for shape, groups, kwargs in cases:
    print(shape, groups, kwargs)


def fill(out):
    for i in range(len(out)):
        out[i] = ("k", i)


got = [None] * 2
fill(got)
for k, v in got:  # ERROR~ `fill` has put pairs there
    print(k, v)

for lo, (name, op) in product((0, 1), {"a": 1}.items()):
    print(lo, name, op)


def later():
    for a, b in range(3):  # ERROR!
        pass
    for a, b in [1, 2]:  # ERROR!
        pass
    a, b = 1  # ERROR!
