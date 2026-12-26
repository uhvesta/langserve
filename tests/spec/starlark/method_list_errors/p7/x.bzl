# Built-in methods: list methods that fail.
def f():
    return [1].pop("0")  # ERROR dynamic type error
