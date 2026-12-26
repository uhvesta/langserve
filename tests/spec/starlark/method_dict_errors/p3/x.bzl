# Built-in methods: dict methods that fail.
def f():
    return {}.get([1])  # ERROR dynamic type error
