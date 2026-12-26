# what a condition says about an unknown value stays a hint after it
def f(cls, x) -> None:
    a = x is True and issubclass(cls, BaseException)
    b = cls
    print(a, b)
            #^ type: type[BaseException]
    c = x
    print(c)
         #^ type: Literal[True]
    if callable(x):
        d = x
        print(d)
