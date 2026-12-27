# an annotated attribute assigned a mismatched value with type: ignore keeps its declared type
class Conn:
    def __init__(self) -> None:
        self.transport: str = None  # type: ignore[assignment]
        t = self.transport
        print(t)
             #^ type: str
