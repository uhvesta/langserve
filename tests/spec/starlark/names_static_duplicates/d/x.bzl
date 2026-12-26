# Function definitions: after a bare star any order is allowed.
def f(a = 1, *, b, c = 2):
    return a + b + c
