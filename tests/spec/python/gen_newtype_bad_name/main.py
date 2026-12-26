# aliases NewType: the base must be a proper class
from typing import NewType, Union

A = NewType("A", Union[int, str])  # ERROR union base
B = NewType("B", int)
