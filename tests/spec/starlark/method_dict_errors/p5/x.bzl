# Built-in methods: dict methods that fail.
def f():
    return {}.update({}, {})  # ERROR dynamic type error
