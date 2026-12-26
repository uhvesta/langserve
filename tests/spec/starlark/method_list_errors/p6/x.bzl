# Built-in methods: list methods that fail.
def f():
    return [1].extend("ab")  # ERROR dynamic type error
