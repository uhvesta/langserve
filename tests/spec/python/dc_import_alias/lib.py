import functools
from dataclasses import dataclass
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from dataclasses import dataclass as record
else:
    record = functools.partial(dataclass, frozen=True)
