# compound_stmts 8.6 sequence and mapping patterns: element types of captures
def f(v: tuple[int, str] | tuple[int, str, bytes]) -> None:
    match v:
        case (a, b):
            a.bit_length()
            b.upper()
        case (a, b, c):
            c.decode()
            b.bit_length()  # ERROR str has no bit_length


def g(d: dict[str, int], xs: list[str]) -> None:
    match d:
        case {"a": n, **rest}:
            n.bit_length()
            rest["b"].bit_length()
    match xs:
        case [first, *others]:
            first.upper()
            others.append("x")
            others.append(1)  # ERROR int into list of str
