# narrowing: excluding float must not re-add int when int is also excluded
def f(value: str | bytes | int | float | None) -> None:
    if value is not None and not isinstance(value, (str, bytes, int, float)):
        a = value
#       ^ type: variable a: Never


def g(x: int | float | str) -> None:
    if not isinstance(x, (int, float)):
        b = x
#       ^ type: variable b: str


def h(x: float) -> None:
    if not isinstance(x, float):
        c = x
#       ^ type: variable c: int
