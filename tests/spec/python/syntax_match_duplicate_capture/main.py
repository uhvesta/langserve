# compound_stmts 8.6.4: a name may be bound only once in a pattern
def f(v: object) -> None:
    match v:
        case [a, a]:  # ERROR! multiple assignments to name in pattern
            pass
