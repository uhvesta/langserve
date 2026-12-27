# overloads: dict.get(K | None) reports error yet infers V | None (and V with matching default)
def f(d: dict[int, str], k: int | None) -> None:
    a = d.get(k)  # ERROR overload
#   ^ type: variable a: str | None
    b = d.get(k, "x")  # ERROR overload
#   ^ type: variable b: str
