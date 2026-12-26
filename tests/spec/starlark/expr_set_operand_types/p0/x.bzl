# Sets: operators take sets, unlike the methods.
def f():
    s = set([1])
    return s | [2]  # ERROR dynamic type error
