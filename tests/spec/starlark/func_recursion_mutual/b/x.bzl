# Functions: non-recursive reuse.
def inc(x):
    return x + 1

def twice(f, x):
    return f(f(x))

def run():
    a = twice(inc, inc(0))
#   ^ type: int
    b = sorted([3, 1], key = inc)
    c = twice(lambda v: v * 2, 1)
    return a, b, c
