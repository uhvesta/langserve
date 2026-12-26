# datamodel 3.2: attributes assigned in any method belong to the instance
class Session:
    def open(self) -> None:
        self.handle = 3
        self.log: list[str] = []

    def use(self) -> None:
        self.handle.bit_length()
        self.log.append("x")
        self.log.append(1)  # ERROR int into list of str
        self.hndle  # ERROR misspelt attribute


class Dynamic:
    def __getattr__(self, name: str) -> int:
        return len(name)


Dynamic().anything.bit_length()
Dynamic().anything.upper()  # ERROR int has no upper
