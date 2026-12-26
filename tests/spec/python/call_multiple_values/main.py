# expressions 6.3.4: a slot filled twice is an error
def f(a: int, b: int) -> None: ...


f(1, b=2)
f(b=2, a=1)
f(1, a=2)  # ERROR! multiple values for a
f(1, 2, c=3)  # ERROR! unexpected keyword
f(1, 2, 3)  # ERROR! too many positional
