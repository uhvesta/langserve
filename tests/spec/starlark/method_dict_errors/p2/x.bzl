# Built-in methods: dict methods that fail.
def f():
    return {}.update(1)  # ERROR dynamic type error
