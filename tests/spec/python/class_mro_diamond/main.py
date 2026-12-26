# datamodel 3.3.3.1 resolving MRO entries: C3 linearisation picks the sibling before the shared base
class Base:
    def who(self) -> object:
        return 0


class Left(Base):
    pass


class Right(Base):
    def who(self) -> str:
        return "r"


class Both(Left, Right):
    pass


Both().who().upper()
Left().who().upper()  # ERROR object has no upper
