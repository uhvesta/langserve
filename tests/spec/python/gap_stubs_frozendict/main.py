# Python 3.15 PEP 814: builtin frozendict construction, lookup, and annotation
fd: frozendict[str, int] = frozendict(a=1, b=2)
print(fd)
#     ^ type: frozendict[str, int]
v = fd["a"]
print(v)
#     ^ type: int
