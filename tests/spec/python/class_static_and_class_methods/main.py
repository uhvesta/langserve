# datamodel 3.2 static and class method objects
class Tool:
    name = "t"

    @staticmethod
    def add(a: int, b: int) -> int:
        return a + b

    @classmethod
    def label(cls, suffix: str) -> str:
        return cls.name + suffix

    def run(self) -> None:
        self.add(1, 2)
        self.label("x")


Tool.add(1, 2)
Tool().add(1, 2)
Tool.label("a").upper()
Tool.label()  # ERROR! missing argument
Tool.run()  # ERROR! missing self
