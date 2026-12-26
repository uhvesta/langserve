# Built-in methods: list methods that fail.
def f():
    return [1].extend(1)  # ERROR dynamic type error
