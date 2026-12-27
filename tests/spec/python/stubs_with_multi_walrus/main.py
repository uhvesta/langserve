# parenthesized multi-item with statement allows named expressions (:=)
class C:
    def __enter__(self) -> int:
        return 1
    def __exit__(self, *a: object) -> None:
        pass

with (a := C(), b := C()):
    x = a
    print(x)
    #     ^ type: C
    y = b
    print(y)
    #     ^ type: C

with ((c := C()) as m, (d := C()) as n):
    z = m + n
    print(z)
    #     ^ type: int
