# Built-in methods: list methods that fail.
def f():
    return [1].remove(2)  # ERROR dynamic type error
