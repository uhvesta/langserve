# semicolon after global/import separates statements cleanly
g = 0
def f() -> int:
    global g; y = g + 1
    import math; z = math.floor(1.5)
    return y + z
