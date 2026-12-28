def mark(*a, **k):
    return lambda x: x

def mark2():
    def inner(x):
        return x
    return inner
