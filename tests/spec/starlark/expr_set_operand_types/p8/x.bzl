# Sets: operators take sets, unlike the methods.
def f():
    return {"a": 1} | [("b", 2)]  # ERROR dynamic type error
