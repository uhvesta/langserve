# Without annotation a parameter takes the type of the one it overrides, but only if both take as many.
from typing import Optional


class Base:
    def set_trace(self, frame: Optional[int] = None) -> None: ...
    def line(self, frame: int) -> None: ...


class Sub(Base):
    def set_trace(self, frame=None, *, commands=None):
        print(frame)
#             ^ type: frame: ? | None

    def line(self, frame):
        print(frame)
#             ^ type: frame: int
