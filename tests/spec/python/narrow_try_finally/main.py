# compound_stmts 8.4: after try the name may hold any value assigned in the body
def f() -> None:
    v: int | str | None = None
    try:
        v = int("1")
    except ValueError:
        v = "bad"
    v.real  # ERROR str has no real
    v = None
    try:
        v = 2
    finally:
        print("done")
    v.bit_length()
