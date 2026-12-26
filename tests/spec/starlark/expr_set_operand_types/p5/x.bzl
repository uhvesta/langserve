# Sets: operators take sets, unlike the methods.
def f():
    return set([1]) < 1  # ERROR dynamic type error
