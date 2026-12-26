# constructors metaclass __call__: its return type wins over __init__
class Factory(type):
    def __call__(cls, raw: str) -> str:
        return raw


class Made(metaclass=Factory):
    def __init__(self, n: int) -> None: ...


Made("x").upper()
Made(1)  # ERROR metaclass __call__ takes str
