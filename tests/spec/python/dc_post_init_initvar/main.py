# dataclasses __post_init__ and InitVar: init-only values are passed to __post_init__
from dataclasses import InitVar, dataclass


@dataclass
class Conn:
    host: str
    password: InitVar[str] = ""
    size: int = 0

    def __post_init__(self, password: str) -> None:
        self.size = len(password)


c = Conn("h", "pw", 1)
c.size.bit_length()
Conn("h", 5)  # ERROR password must be str
