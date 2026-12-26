# generics variance: declared covariant and contravariant type variables
from typing import Generic, TypeVar

T_co = TypeVar("T_co", covariant=True)
T_contra = TypeVar("T_contra", contravariant=True)


class Source(Generic[T_co]):
    pass


class Sink(Generic[T_contra]):
    pass


a: Source[float] = Source[int]()
b: Source[int] = Source[float]()  # ERROR not covariant that way
c: Sink[int] = Sink[float]()
d: Sink[float] = Sink[int]()  # ERROR not contravariant that way
