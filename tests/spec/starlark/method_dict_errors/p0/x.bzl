# Built-in methods: dict methods that fail.
def f():
    return {}.pop("a")  # ERROR dynamic type error
