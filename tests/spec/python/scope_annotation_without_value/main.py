# simple_stmts 7.2.2: an annotation without value declares but does not bind
def f() -> None:
    pending: int
    print(pending)  # ERROR! unbound


def g(flag: bool) -> str:
    out: str
    if flag:
        out = "y"
    else:
        out = "n"
    return out
