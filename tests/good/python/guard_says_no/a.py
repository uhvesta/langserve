def f() -> tuple[int, int]:
    x = 0
    match x:
        case (0 as z) | (1 as z) if (w := x):
            pass
    return z, w
