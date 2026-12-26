# Built-in methods: list methods that fail.
def f():
    return [].pop()  # ERROR dynamic type error
