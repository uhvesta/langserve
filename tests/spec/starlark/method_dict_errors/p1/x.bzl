# Built-in methods: dict methods that fail.
def f():
    return {}.popitem()  # ERROR dynamic type error
