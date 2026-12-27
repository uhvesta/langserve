# compound_stmts 8.6.4: repeated attribute name in class pattern
class A:
    x: int
def f(v: object) -> None:
    match v:
        case A(x=a, x=b):  # ERROR! attribute name repeated in class pattern
            pass
