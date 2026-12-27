# compound_stmts 8.6: an irrefutable case block must be the last one
def f(v: int) -> None:
    match v:
        case other:  # ERROR! irrefutable pattern makes remaining unreachable
            pass
        case 1:
            pass
