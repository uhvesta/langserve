# Sets: operators take sets, unlike the methods.
def f():
    s = set([1])
    return s[0]  # ERROR dynamic type error
