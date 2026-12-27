# compound_stmts 8.6.4: multiple starred names in sequence pattern
def f(v: object) -> None:
    match v:
        case [*a, *b]:  # ERROR! multiple starred names in sequence pattern
            pass
