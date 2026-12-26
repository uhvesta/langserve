# simple_stmts 7.5 del and 7.3 assert: targets and narrowing
class A:
    x: int = 0


def f(a: A, d: dict[str, int], o: object) -> None:
    del d["k"]
    del d[0]  # ERROR key type
    assert isinstance(o, str), o
    o.upper()
    del a.y  # ERROR no attribute y
