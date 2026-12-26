# Name binding: locals, unlike globals, are rebound freely.
def _f():
    x = 1
    x = x + 1
    x += 1
    return x

Y = _f()
