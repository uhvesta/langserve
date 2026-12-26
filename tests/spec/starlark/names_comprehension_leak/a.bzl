# Comprehensions: reading a loop variable after the comprehension.
def f():
    squares = [i * i for i in range(3)]
    return squares, i  # ERROR undefined
