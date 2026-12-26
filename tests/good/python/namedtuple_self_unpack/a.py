from typing import NamedTuple, Union


class Style: ...


class Span(NamedTuple):
    start: int
    end: int
    style: Union[str, Style]

    def move(self, offset: int) -> "Span":
        start, end, style = self
        return Span(start + offset, end + offset, style)
