# `ast.TypeVar` is a node of the syntax tree; only `typing`'s `TypeVar` makes a type variable.
import ast
from typing import TypeVar

params: list[ast.type_param] = [ast.TypeVar("T")]
node = ast.TypeVar("U")
print(node)
print(node.bound)
#          ^ type: bound: expr | None
T = TypeVar("T")
print(T.__name__)
#       ^ type: __name__: str
