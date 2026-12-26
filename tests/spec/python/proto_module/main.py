# protocol modules as implementations of protocols
from typing import Protocol

import settings


class Config(Protocol):
    timeout: int

    def reload(self) -> None: ...


class Other(Protocol):
    missing: str


c: Config = settings
c.timeout.bit_length()
o: Other = settings  # ERROR module lacks member
