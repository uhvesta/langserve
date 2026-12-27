# typeshed stdlib symbols resolved cleanly under Python 3.13 baseline
import inspect
import pathlib
import re
import typing
import urllib.parse

err_cls = re.PatternError
print(err_cls)
#     ^ type: type[error]
alias_cls = typing.TypeAliasType
print(alias_cls)
#     ^ type: type[TypeAliasType]
empty = inspect.Parameter.empty
print(empty)
#     ^ type: type[_empty]
parts = urllib.parse.urlsplit("https://example.com")
print(parts)
#     ^ type: SplitResult
p = pathlib.Path("a/b.py").with_stem("c")
print(p)
#     ^ type: Path
