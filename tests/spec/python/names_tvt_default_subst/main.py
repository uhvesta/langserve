# TypeVarTuple default substitutes earlier type arguments
class Box[T = int, *Ts = *tuple[T, str]]:
    def get(self) -> tuple[*Ts]: ...

def f(b: Box[bytes]) -> None:
    r = b.get()
    print(r)
         #^ type: tuple[bytes, str]
