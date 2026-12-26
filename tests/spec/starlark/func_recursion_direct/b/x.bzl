# Functions: the recursive branch is not taken.
def f(n):
    if n > 0:
        return f(n - 1)
    return 0
