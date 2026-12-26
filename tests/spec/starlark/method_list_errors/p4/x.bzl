# Built-in methods: list methods that fail.
def f():
    return [1].insert("0", 1)  # ERROR dynamic type error
