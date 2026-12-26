# fail: not reached on the branches taken.
def _check(x):
    if x < 0:
        fail("negative", x)
    return x

def f():
    return _check(1) if True else fail("never")
