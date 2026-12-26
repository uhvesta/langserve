# Sets: operators take sets, unlike the methods.
def f():
    s = set([1])
    return s - [1]  # ERROR dynamic type error
