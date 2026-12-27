# dataclasses kw_only=True: affects only the fields of that class
from dataclasses import dataclass


@dataclass(kw_only=True)
class Base:
    flag: bool = False


@dataclass
class Child(Base):
    name: str


Child("n")
Child("n", flag=True).flag.bit_length()
Child("n", True)  # ERROR! flag is keyword only
