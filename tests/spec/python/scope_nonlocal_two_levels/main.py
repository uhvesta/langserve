# simple_stmts 7.13 nonlocal: reaches past an intermediate function that only reads
def outer() -> int:
    n = 1

    def middle() -> None:
        def inner() -> None:
            nonlocal n
            n += 1

        inner()
        print(n)

    middle()
    return n


outer().bit_length()
