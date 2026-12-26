# Built-in methods: dict methods that fail.
def f():
    return {}.keys(1)  # ERROR dynamic type error
