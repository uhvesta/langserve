# a condition kept in a local name narrows where the name is tested
def f(value: str | None, other: int | str) -> None:
    given = value is not None
    if given:
        value.upper()
    #    ^ type: str
    number = isinstance(other, int)
    if number:
        other
    #    ^ type: int


def g(value: str | None) -> None:
    value.upper()  # ERROR may be None
