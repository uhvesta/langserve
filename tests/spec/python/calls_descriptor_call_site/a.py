# narrowing: call_site specializing an unannotated descriptor must not keep dead `if obj is None` branch
class Prop:
    def __init__(self, key: str) -> None:
        self.key = key

    def __get__(self, obj, owner=None):
        if obj is None:
            return owner
        return obj.get(self.key)


class Sig(dict[str, int]):
    args = Prop("args")


def f(s: Sig) -> None:
    a = s.args
#   ^ type: variable a: int | None
    b = Sig.args
#   ^ type: variable b: type[Sig]
