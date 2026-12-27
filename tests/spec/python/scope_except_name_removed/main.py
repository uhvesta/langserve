# compound_stmts 8.4 except clause: the target is deleted at the end of the handler
def f() -> None:
    try:
        int("x")
    except ValueError as err:
        print(err.args)
    print(err)  # ERROR! name unbound after except block


def g() -> None:
    saved: Exception | None = None
    try:
        int("x")
    except (ValueError, TypeError) as err:
        saved = err
    print(saved)
