# tuples type compatibility: fixed, unbounded and unpacked forms
def f(a: tuple[int, ...], b: tuple[int, int], c: tuple[int, *tuple[str, ...]]) -> None:
    x: tuple[int, ...] = b
    y: tuple[int, int] = a  # ERROR unbounded to fixed
    c[0].bit_length()
    z: tuple[object, ...] = c
    w: tuple[int, str] = c  # ERROR unbounded to fixed


g: tuple[int, *tuple[str, ...]] = (1, "a", "b")
h: tuple[int, *tuple[str, ...]] = (1,)
i: tuple[int, *tuple[str, ...]] = (1, 2)  # ERROR int where str expected
j: tuple[()] = ()
k: tuple[int] = (1, 2)  # ERROR too many elements
