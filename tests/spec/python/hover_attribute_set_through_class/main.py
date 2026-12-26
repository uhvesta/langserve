# `C.x = ...` in a method of C is another value of x
class C:
    last = None
    def f(self) -> None:
        C.last = self
def g() -> None:
    a = C.last
    print(a)
         #^ type: C | None
