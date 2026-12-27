# compound_stmts 8.6.4: multiple double-starred names in mapping pattern
def f(v: object) -> None:
    match v:
        case {**a, **b}:  # ERROR! multiple double-starred names in mapping pattern
            pass
