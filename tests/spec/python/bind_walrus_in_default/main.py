# `:=` in a default or a decorator binds outside the function
def f(x: int = (n := 3)) -> int:
    return x
print(n)
def g() -> int:
    return n
