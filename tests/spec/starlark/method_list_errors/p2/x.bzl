# Built-in methods: list methods that fail.
def f():
    return [1].pop(5)  # ERROR dynamic type error
