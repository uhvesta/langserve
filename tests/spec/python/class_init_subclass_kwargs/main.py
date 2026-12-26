# datamodel 3.3.3 __init_subclass__: class keywords are passed to it
class Plugin:
    def __init_subclass__(cls, *, name: str, priority: int = 0) -> None:
        super().__init_subclass__()


class Ok(Plugin, name="a"):
    pass


class Also(Plugin, name="b", priority=2):
    pass


class Missing(Plugin):  # ERROR name is required
    pass
