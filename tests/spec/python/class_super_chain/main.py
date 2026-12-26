# datamodel 3.3: super() follows the MRO of the runtime class
class Root:
    def ping(self, n: int) -> str:
        return str(n)


class Mid(Root):
    def ping(self, n: int) -> str:
        return super().ping(n).upper()

    def bad(self) -> int:
        return super().ping(1)  # ERROR str returned as int

    def gone(self) -> None:
        super().absent()  # ERROR no attribute on super

    @classmethod
    def make(cls) -> "Mid":
        return cls()


Mid.make().ping(1).isupper()
