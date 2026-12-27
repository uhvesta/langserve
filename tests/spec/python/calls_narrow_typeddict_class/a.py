# narrowing: a TypedDict (dict at runtime) narrowed by isinstance(x, MockSchema) yields MockSchema, not <subclass of ...>
from typing import Mapping, TypedDict


class SchemaTD(TypedDict):
    type: str


class MockSchema(Mapping[str, object]):
    def __getitem__(self, k: str) -> object: ...
    def __iter__(self): ...
    def __len__(self) -> int: return 0
    def rebuild(self) -> None: ...


def f(x: SchemaTD | MockSchema) -> None:
    if isinstance(x, MockSchema):
        y = x
#       ^ type: variable y: MockSchema


def g(x: SchemaTD) -> None:
    if isinstance(x, MockSchema):
        z = x
#       ^ type: variable z: MockSchema
        x.rebuild()
#         ^ def: a.py:13
