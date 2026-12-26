# Sets: operators take sets, unlike the methods.
def f():
    s = set([1])
    return s & {}  # ERROR dynamic type error
