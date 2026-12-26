# compound_stmts 8.7: *args is a tuple and **kwargs a dict inside the body
def f(*args: int, **kwargs: str) -> None:
    args[0].bit_length()
    kwargs["a"].upper()
    for k, v in kwargs.items():
        k.upper()
        v.upper()
    print(args)
         #^ type: tuple[int, ...]
    print(kwargs)
         #^ type: dict[str, str]
    args.append(1)  # ERROR tuple has no append


f(1, 2, x="a")
f(1, "2")  # ERROR str in int varargs
