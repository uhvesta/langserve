from __future__ import annotations


class M:
    def __init__(self, lines: list[str]) -> None:
        self.lines = lines

    def __str__(self) -> str:
        return "\n".join(self.lines)

    def add(self, s: str | None = None) -> list[str]:
        return self.lines

    def str(self) -> str:
        return str(self)
