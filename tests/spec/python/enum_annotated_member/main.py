# enums defining members: annotating a member is an error, bare annotation is not a member
from enum import Enum


class Pet(Enum):
    genus: str
    CAT = 1
    DOG: int = 2  # ERROR enum members should not be annotated
