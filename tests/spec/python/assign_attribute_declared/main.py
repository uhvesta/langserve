# annotations: declared attribute types constrain assignments from anywhere
class Cfg:
    retries: int
    name: str | None = None

    def __init__(self) -> None:
        self.retries = 0
        self.tags: list[str] = []


c = Cfg()
c.retries = 3
c.retries = "3"  # ERROR str for int
c.name = "x"
c.name.upper()
c.tags = [1]  # ERROR list of int
c.undeclared = 1  # ERROR unknown attribute
