# The target of an assignment shows what is put there, also in a module.
import logging
from typing import Optional, Union


class Mock:
    @property
    def folder(self) -> Optional[str]: ...

    @folder.setter
    def folder(self, v: Union[str, int, None]) -> None: ...


def put(m: Mock, v: Union[str, int, None]) -> None:
    logging.lastResort = None
#           ^ type: None
    last = logging.lastResort
    print(last)
#         ^ type: last: None
    m.folder = v
    # What comes out is what the getter gives, not what was put in.
    f = m.folder
    print(f)
#         ^ type: f: str | None


def other() -> None:
    last = logging.lastResort
    print(last)
#         ^ type: last: Handler | None
