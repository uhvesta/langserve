# PEP 750: template string literals resolve to Template
x = 1
t = t"hello {x!r:>5}"
print(t)
#     ^ type: Template
s = t.strings
print(s)
#     ^ type: tuple[str, ...]
