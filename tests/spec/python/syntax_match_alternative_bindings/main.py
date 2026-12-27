# compound_stmts 8.6.4.1 or patterns: every alternative must bind the same names
def f(v: object) -> None:
    match v:
        case (1, x) | (x, 2):
            pass
        case [y] | 3:  # ERROR! alternatives bind different names
            pass
