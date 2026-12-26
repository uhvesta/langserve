# Built-in methods: dict methods that fail.
def f():
    return {}.setdefault([], 1)  # ERROR dynamic type error
