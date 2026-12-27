# PEP 810: lazy import and lazy from with semicolons and submodules
lazy import json; _j = json.dumps(1)
lazy from urllib.parse import urlsplit
lazy from collections import abc

u = urlsplit("https://example.com")
print(u)
#     ^ type: SplitResult
print(_j)
#     ^ type: str
_m = abc.Mapping
