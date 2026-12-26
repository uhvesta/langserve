# class-compat / callables: overrides may widen parameters and narrow returns
class Base:
    def get(self, key: int) -> object:
        return key

    def put(self, key: str) -> None: ...


class Good(Base):
    def get(self, key: int | str, default: int = 0) -> str:
        return ""


class Bad(Base):
    def put(self, key: int) -> None: ...  # ERROR parameter type narrowed


Good().get("a").upper()
