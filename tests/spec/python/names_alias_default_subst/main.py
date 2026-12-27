# bare generic type alias substitutes earlier param defaults into later ones
type Pair[T = int, U = T] = tuple[T, U]

def f(a: Pair) -> Pair:
    x = a[1]
    print(x)
         #^ type: int
    return a
