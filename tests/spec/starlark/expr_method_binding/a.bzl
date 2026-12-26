# Dot expressions: getattr, hasattr and dir.
def f():
    parts = []
    add = parts.append
    add("a")
    v = parts[0]
#   ^ type: string
    split = getattr("a.b", "split")
#   ^ type: builtin_function_or_method
    w = split(".")
#   ^ type: list
    x = getattr("a", "nope", 3)
#   ^ type: int
    y = hasattr([], "append")
#   ^ type: bool
    z = dir({})
#   ^ type: list
    return v, w, x, y, z
