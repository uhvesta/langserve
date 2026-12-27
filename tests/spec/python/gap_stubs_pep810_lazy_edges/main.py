# PEP 810 lazy import edge cases: comma list, dotted alias, parenthesized from, semicolon, soft keyword
lazy import json, math
lazy import urllib.parse as up
lazy from urllib.parse import (
    urlsplit as us,
    urlparse,
)
x = 1; lazy import json as j2; y = j2.dumps(x)
lazy = 1
z = lazy + 2

a = json.dumps(1)
print(a)
#     ^ type: str
b = math.sqrt(4)
print(b)
#     ^ type: float
u1 = up.urlsplit("https://example.com")
print(u1)
#     ^ type: SplitResult[str]
u2 = us("https://example.com")
print(u2)
#     ^ type: SplitResult[str]
print(y)
#     ^ type: str
print(z)
#     ^ type: Literal[3]
